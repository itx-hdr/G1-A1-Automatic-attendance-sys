"""Paired SG02 recovery on archived baseline boxes plus a separate tiled pilot.

No identities are assigned. Private crops, landmarks and tensors stay local.
Baseline decisions are read from the complete prior experiment, not rerun or
silently replaced. Additional detector hypotheses have no manual recall labels.
"""
import argparse
from collections import Counter,defaultdict
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import time

import cv2
import numpy as np

from sg2_face_quality.geometry import box_iou
from sg2_face_quality.recovery import RECOVERY_VERSION,RecoveryProcessor,gamma_lut
from classroom_detector import ClassroomDetector
from video_evaluation import DEFAULT_VIDEO,ROOT,image_write,sha256_file,stats,write_json


def verify_recovery(result,pair,image,diagnostics):
    if not result['accepted']:
        assert pair is None and result['rejection_reasons']
        return
    assert pair is not None and not result['rejection_reasons']
    rgb,tensor=pair
    assert rgb.dtype==np.uint8 and rgb.shape==(112,112,3)
    assert tensor.dtype==np.float32 and tensor.shape==(3,112,112)
    assert tensor.flags.c_contiguous and np.isfinite(tensor).all()
    expected=(rgb.astype(np.float32)-127.5).transpose(2,0,1)/127.5
    np.testing.assert_allclose(tensor,expected,atol=1e-7)
    warped=cv2.warpAffine(image,np.array(result['alignment']['matrix']),(112,112),flags=cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    expected_rgb=cv2.cvtColor(warped,cv2.COLOR_BGR2RGB)
    if diagnostics['gamma']!=1:
        expected_rgb=cv2.LUT(expected_rgb,gamma_lut(diagnostics['gamma']))
    np.testing.assert_array_equal(rgb,expected_rgb)
    assert -1<=tensor.min() and tensor.max()<=1


def greedy_matches(original,proposals):
    pairs=sorted([(box_iou(old['bbox'],new['bbox']),i,j) for i,old in enumerate(original)
                  for j,new in enumerate(proposals)],reverse=True)
    used_old,used_new=set(),set()
    for overlap,i,j in pairs:
        if overlap>=.35 and i not in used_old and j not in used_new:
            used_old.add(i);used_new.add(j)
    return used_old,used_new


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video',type=Path,default=DEFAULT_VIDEO)
    parser.add_argument('--baseline-run',type=Path)
    parser.add_argument('--pilot-frames',type=int,default=12)
    args=parser.parse_args()
    if not 0<=args.pilot_frames<=24:
        parser.error('--pilot-frames must be between 0 and 24')
    results=ROOT/'evaluation/results'
    latest=json.loads((results/'video_latest.json').read_text(encoding='utf-8'))
    baseline_run=args.baseline_run or results/latest['summary']['run']
    baseline=json.loads((baseline_run/'summary.json').read_text(encoding='utf-8'))
    manifest=json.loads((baseline_run/'source_manifest.json').read_text(encoding='utf-8'))
    if baseline['status']!='completed' or sha256_file(args.video)!=baseline['source']['sha256']:
        parser.error('A complete baseline run of this exact video is required')
    records=defaultdict(list)
    for line in (baseline_run/'private_face_diagnostics.jsonl').open(encoding='utf-8'):
        record=json.loads(line)
        if record['profile']=='standard':records[record['frame_id']].append(record['quality_function_result'])
    assert sum(map(len,records.values()))==baseline['counts']['face_observations']
    assert sum(int(face['accepted']) for faces in records.values() for face in faces)==baseline['counts']['standard_accepted']
    samples=manifest['samples']
    selected=set(np.linspace(0,len(samples)-1,min(12,len(samples)),dtype=int))
    pilot_selected=set(np.linspace(0,len(samples)-1,min(args.pilot_frames,len(samples)),dtype=int)) if args.pilot_frames else set()
    old_frames={frame['frame_id']:frame for frame in latest['selected_frames']}
    run=results/('recovery-'+time.strftime('%Y%m%d-%H%M%S'))
    run.mkdir(exist_ok=False)
    cv2.setNumThreads(2)
    processor=RecoveryProcessor()
    tiled=ClassroomDetector()
    cap=cv2.VideoCapture(str(args.video))
    if not cap.isOpened():raise RuntimeError('Video could not open')
    reasons=Counter();cleared=Counter();methods=Counter();transitions=Counter()
    accepted=verified=previews=gamma_count=0
    face_ms=[];frame_ms=[];display_frames=[];frame_rows=[];pilot_rows=[]
    started=time.perf_counter()
    try:
        with (run/'private_diagnostics.jsonl').open('w',encoding='utf-8') as log:
            for ordinal,sample in enumerate(samples):
                frame_id=sample['decoded_frame']
                cap.set(cv2.CAP_PROP_POS_FRAMES,frame_id)
                ok,image=cap.read()
                actual=round(cap.get(cv2.CAP_PROP_POS_FRAMES))-1
                if not ok or actual!=frame_id:raise RuntimeError(f'Cannot verify frame {frame_id}')
                digest=hashlib.sha256(image.tobytes()).hexdigest()
                assert digest==sample['source_pixels_sha256'],'Video frame differs from baseline'
                faces=records[frame_id]
                saved={'frame_id':frame_id,'sample_index':ordinal,'timestamp_seconds':sample['timestamp_seconds'],'faces':[]}
                display=image.copy() if ordinal in selected else None
                total_ms=0.;frame_accepted=0
                old_by_index={face['face_index']:face for face in old_frames.get(frame_id,{}).get('faces',[])}
                for old in faces:
                    face={'bbox':old['bbox'],'confidence':old['detection_confidence']}
                    # Existing actual SG02 landmarks can be reused, never mock points.
                    tick=time.perf_counter()
                    result,pair,roi=processor.process_face(image,face,old['face_index'],detector_points=old['landmarks'])
                    elapsed=(time.perf_counter()-tick)*1000
                    diagnostics=dict(processor.last_diagnostics)
                    if diagnostics['landmark_method']=='original_frame_detector':
                        diagnostics['landmark_method']='reused_baseline_sg02_landmarks'
                    methods.update([diagnostics['landmark_method']])
                    total_ms+=elapsed;face_ms.append(elapsed)
                    accepted+=int(result['accepted']);frame_accepted+=int(result['accepted'])
                    verified+=int(result['accepted']);gamma_count+=int(result['accepted'] and diagnostics['gamma']!=1)
                    previews+=int(processor.last_preview is not None)
                    reasons.update(result['rejection_reasons'])
                    transitions.update([f'{"accept" if old["accepted"] else "reject"}_to_{"accept" if result["accepted"] else "reject"}'])
                    if result['accepted'] and not old['accepted']:cleared.update(old['rejection_reasons'])
                    verify_recovery(result,pair,image,diagnostics)
                    log.write(json.dumps({'frame_id':frame_id,'baseline':old,'recovery':result,'diagnostics':diagnostics,
                                          'process_face_ms':elapsed},allow_nan=False)+'\n')
                    if display is not None:
                        key=f'frame-{ordinal:03d}-face-{old["face_index"]:03d}'
                        roi_path=run/'previews'/(key+'-roi.png');image_write(roi_path,roi)
                        aligned_path=None
                        if processor.last_preview is not None:
                            aligned_path=run/'previews'/(key+'-aligned.png')
                            image_write(aligned_path,cv2.cvtColor(processor.last_preview,cv2.COLOR_RGB2BGR))
                        if pair is not None:
                            tensor_path=run/'examples'/(key+'-tensor.npy');tensor_path.parent.mkdir(exist_ok=True)
                            np.save(tensor_path,pair[1],allow_pickle=False)
                        saved['faces'].append(dict(result,diagnostics=diagnostics,
                            baseline_accepted=old['accepted'],baseline_reasons=old['rejection_reasons'],
                            roi_image=roi_path.relative_to(results).as_posix(),
                            aligned_image=aligned_path.relative_to(results).as_posix() if aligned_path else None,
                            baseline_aligned_image=old_by_index.get(old['face_index'],{}).get('aligned_image')))
                        x,y,w,h=[round(v) for v in face['bbox']]
                        color=(60,205,80) if result['accepted'] else (60,65,225)
                        cv2.rectangle(display,(x,y),(x+w,y+h),color,2)
                        cv2.putText(display,str(old['face_index']),(x,max(18,y-4)),cv2.FONT_HERSHEY_SIMPLEX,.55,color,2)
                frame_ms.append(total_ms)
                if display is not None:
                    path=run/'previews'/f'frame-{ordinal:03d}.jpg'
                    image_write(path,cv2.resize(display,(1600,900),interpolation=cv2.INTER_AREA))
                    saved['image']=path.relative_to(results).as_posix();display_frames.append(saved)
                if ordinal in pilot_selected:
                    proposals,detector_ms=tiled.detect(image)
                    old_set,new_set=greedy_matches(faces,proposals)
                    pilot_view=image.copy();extra_accepted=0
                    pilot_faces=[]
                    for index,proposal in enumerate(proposals):
                        result,pair,roi=processor.process_face(image,proposal,index,detector_points=proposal['landmarks'])
                        verify_recovery(result,pair,image,processor.last_diagnostics)
                        additional=index not in new_set
                        extra_accepted+=int(additional and result['accepted'])
                        if additional:
                            x,y,w,h=[round(v) for v in proposal['bbox']]
                            cv2.rectangle(pilot_view,(x,y),(x+w,y+h),(0,180,255),2)
                            key=f'pilot-{ordinal:03d}-face-{index:03d}'
                            path=run/'previews'/(key+'-roi.png');image_write(path,roi)
                            aligned=None
                            if processor.last_preview is not None:
                                aligned=run/'previews'/(key+'-aligned.png')
                                image_write(aligned,cv2.cvtColor(processor.last_preview,cv2.COLOR_RGB2BGR))
                            pilot_faces.append(dict(result,roi_image=path.relative_to(results).as_posix(),
                                aligned_image=aligned.relative_to(results).as_posix() if aligned else None,
                                diagnostics=processor.last_diagnostics,detection_pass=proposal['detection_pass']))
                    path=run/'previews'/f'pilot-{ordinal:03d}.jpg'
                    image_write(path,cv2.resize(pilot_view,(1600,900),interpolation=cv2.INTER_AREA))
                    pilot_rows.append({'frame_id':frame_id,'baseline_boxes':len(faces),'tiled_boxes':len(proposals),
                        'matched_boxes':len(old_set),'additional_candidates':len(proposals)-len(new_set),
                        'unmatched_baseline_boxes':len(faces)-len(old_set),'additional_candidates_accepted':extra_accepted,
                        'detector_wall_ms':detector_ms,'image':path.relative_to(results).as_posix(),
                        'additional_faces':pilot_faces})
                assert hashlib.sha256(image.tobytes()).hexdigest()==digest
                frame_rows.append({'frame_id':frame_id,'faces':len(faces),'recovery_accepted':frame_accepted})
                if ordinal%15==0 or ordinal+1==len(samples):
                    print(json.dumps({'completed_samples':ordinal+1,'planned_samples':len(samples),'accepted':accepted,
                                      'elapsed_seconds':round(time.perf_counter()-started,1)}),flush=True)
    except Exception as error:
        write_json(run/'failure.json',{'status':'failed','completed_samples':len(frame_rows),'error':str(error)})
        raise
    finally:cap.release()
    pilot_aggregates={key:sum(row[key] for row in pilot_rows) for key in ('baseline_boxes','tiled_boxes','matched_boxes',
        'additional_candidates','unmatched_baseline_boxes','additional_candidates_accepted')}
    summary={'status':'completed','version':RECOVERY_VERSION,'run':run.name,'baseline_run':baseline_run.name,
        'date':time.strftime('%Y-%m-%d'),'source':baseline['source'],'paired_frames':len(samples),
        'paired_face_observations':len(face_ms),'baseline_accepted':baseline['counts']['standard_accepted'],
        'recovery_accepted':accepted,'recovery_rejected':len(face_ms)-accepted,'accepted_tensors_verified':verified,
        'transitions':dict(transitions),'original_reasons_on_newly_accepted_faces_overlapping':dict(cleared),
        'remaining_reasons_overlapping':dict(reasons),'landmark_methods':dict(methods),
        'accepted_with_gamma':gamma_count,'alignment_previews':previews,'config':asdict(processor.config),
        'quality_ms_per_face':stats(face_ms),'quality_sum_ms_per_frame':stats(frame_ms),
        'paired_timing_scope':'Reuses archived baseline landmarks where available; not comparable to full baseline inference or end-to-end FPS.',
        'tiled_detector_pilot':{'frames':len(pilot_rows),**pilot_aggregates,
            'mean_detector_wall_ms':float(np.mean([row['detector_wall_ms'] for row in pilot_rows])) if pilot_rows else None,
            'settings':'Full960 plus four 60%-axis overlapping tiles at max side1536; score0.7, NMS0.35, greedy IoU0.35 matching.',
            'scope':'Additional hypotheses and geometric matching only; no ground-truth recall/precision; not pooled with paired SG02 counts.'},
        'input_pixels_and_seeks_verified':True,'wall_seconds':time.perf_counter()-started,
        'limits':['One existing classroom session; exploratory camera profile developed after inspecting baseline failures.',
            'No manual usability, detection, pose or identity labels; no recognition accuracy or improvement claim.',
            'Yaw60/pitch50/roll85 are provisional tolerances, not learned calibration. No inferred camera intrinsics.',
            'Similarity warp corrects roll, scale and position. It cannot undo 3D self-occlusion from yaw/pitch.',
            'Gamma is bounded0.6..1.6 for recoverable exposure only. Native size, blur and clipping remain decisive.',
            'Rejected aligned previews are diagnostic only; no accepted tensor is emitted for them.',
            'V1 fields, RGB112, CHWfloat32 and normalization remain compatible; real SG03 impact is pending.',
            'WindowsCPU, two OpenCVthreads; no Jetson, GPU, continuous live or attendance benchmark.']}
    write_json(run/'summary.json',summary);write_json(run/'frame_metrics.json',frame_rows)
    payload={'summary':summary,'selected_frames':display_frames,'detector_pilot':pilot_rows}
    write_json(run/'private_viewer.json',payload)
    write_json(results/'recovery_summary_latest.json',summary)
    write_json(results/'recovery_latest.json',payload)
    (results/'recovery_data.js').write_text('window.SG02_RECOVERY='+json.dumps(payload,allow_nan=False)+';',encoding='utf-8')
    print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':main()

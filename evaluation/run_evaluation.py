"""Reproducible Week 8 SG2 experiment on the supplied 60 student photos."""
import argparse
from collections import Counter,defaultdict
from dataclasses import asdict,replace
import csv
import hashlib
import json
import platform
from pathlib import Path
import sys
import time
import cv2
import numpy as np
from adapter import Detector,source_message
from sg2_face_quality.config import QualityConfig
from sg2_face_quality.pipeline import Pipeline
from sg2_face_quality.quality import QualityProcessor,basic_metrics,hard_reasons
from sg2_face_quality.geometry import roi_bounds
from sg2_face_quality.storage import ArtifactStore,load_artifact
from sg2_face_quality.protocol import validate_input,validate_output
from sg2_face_quality.model import MODEL_SHA256,download_model

ROOT=Path(__file__).resolve().parents[1]


def save_image(path,image):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not cv2.imwrite(str(path),image):
        raise OSError(f'Cannot write {path}')


def preview(image,faces):
    h,w=image.shape[:2]; scale=min(1.,960/max(h,w))
    out=cv2.resize(image,(round(w*scale),round(h*scale)))
    for face in faces:
        x,y,bw,bh=face['bbox']; color=(87,180,35) if face['accepted'] else (65,65,220)
        cv2.rectangle(out,(round(x*scale),round(y*scale)),(round((x+bw)*scale),round((y+bh)*scale)),color,2)
        for p in face['landmarks'] or []:
            cv2.circle(out,tuple(round(v*scale) for v in p),3,(0,210,255),-1)
    return out


def json_write(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8')


def verify_pair(face,root,image):
    if not face['accepted']:
        assert face['aligned_face'] is None and face['tensor'] is None
        assert face['rejection_reasons']
        return
    rgb=load_artifact(face['aligned_face'],root)
    tensor=load_artifact(face['tensor'],root)
    assert rgb.shape==(112,112,3) and rgb.dtype==np.uint8
    assert tensor.shape==(3,112,112) and tensor.dtype==np.float32
    np.testing.assert_allclose(tensor,(rgb.astype(np.float32)-127.5).transpose(2,0,1)/127.5,atol=1e-7)
    affine=np.asarray(face['alignment']['matrix'])
    expected=cv2.cvtColor(cv2.warpAffine(image,affine,(112,112),flags=cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_CONSTANT,borderValue=0),cv2.COLOR_BGR2RGB)
    np.testing.assert_array_equal(rgb,expected)
    assert np.isfinite(tensor).all() and tensor.min()>=-1 and tensor.max()<=1


def variant(image,face,kind):
    box=face['bbox']; conf=face['confidence']
    if kind=='blur':
        out=cv2.GaussianBlur(image,(0,0),max(box[2:])/12)
    elif kind=='dark': out=np.clip(image.astype(np.float32)*.08,0,255).astype(np.uint8)
    elif kind=='bright': out=np.clip(image.astype(np.float32)*.05+242,0,255).astype(np.uint8)
    elif kind=='small':
        scale=24/max(box[2:]); h,w=image.shape[:2]
        nw,nh=max(1,round(w*scale)),max(1,round(h*scale))
        out=cv2.resize(image,(nw,nh),interpolation=cv2.INTER_AREA)
        box=[box[0]*nw/w,box[1]*nh/h,box[2]*nw/w,box[3]*nh/h]
    else: raise ValueError(kind)
    return out,{'bbox':box,'confidence':conf}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'evaluation/results')
    args=parser.parse_args()
    result_root=args.output.resolve(); result_root.mkdir(parents=True,exist_ok=True)
    run=result_root/('run-'+time.strftime('%Y%m%d-%H%M%S'))
    run.mkdir(exist_ok=False)
    download_model(); cv2.setNumThreads(2)
    detector=Detector(); config=QualityConfig(); processor=QualityProcessor(config)
    frame_root=run/'frames'; artifact_root=run/'faces'
    store=ArtifactStore(artifact_root,archive=True,max_files=4096,max_bytes=256*1024*1024)
    pipeline=Pipeline(processor,store,frame_root)
    photos=sorted((ROOT/'datasets/Database').glob('*.jpeg'))
    if len(photos)!=60: raise ValueError(f'Expected 60 supplied photos, found {len(photos)}')
    manifest=[]; records=[]; inputs=[]; outputs=[]; controls=[]; cached=[]; timings=[]
    for index,path in enumerate(photos):
        image=cv2.imread(str(path))
        if image is None: raise ValueError(f'Unreadable image {path}')
        person,view=path.stem.rsplit('_',1)
        manifest.append({'file':path.name,'person_label':person,'view_label':view,
                         'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                         'width':image.shape[1],'height':image.shape[0]})
        found,ms=detector.detect(image)
        source=source_message(image,found,index,frame_root/f'{index:03d}.npy',ms)
        before=hashlib.sha256(image.tobytes()).hexdigest()
        message=pipeline.process(source); validate_output(message)
        assert before==hashlib.sha256(image.tobytes()).hexdigest()
        inputs.append(source); outputs.append(message); timings.append(message['processing_ms'])
        key=f'photo-{index:03d}'; annotated=run/f'previews/{key}.jpg'
        save_image(annotated,preview(image,message['faces']))
        faces=[]
        for j,face in enumerate(message['faces']):
            verify_pair(face,artifact_root,image)
            x,y,w,h=face['roi_bbox']; roi=run/f'previews/{key}-{j}-roi.jpg'
            save_image(roi,image[y:y+h,x:x+w])
            align=None
            if face['accepted']:
                rgb=load_artifact(face['aligned_face'],artifact_root)
                align=run/f'previews/{key}-{j}-aligned.png'
                save_image(align,cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR))
            faces.append(dict(face,roi_image=roi.relative_to(result_root).as_posix(),
                              aligned_image=align.relative_to(result_root).as_posix() if align else None))
        records.append({'file':path.name,'person':person,'view':view,'kind':'original',
                        'image':annotated.relative_to(result_root).as_posix(),'faces':faces,
                        'detection_ms':ms,'sg2_ms':message['processing_ms']})
        cached.append((image,found,message))
        print(f'{index+1}/60 {path.name}: {len(found)} detections, {sum(f["accepted"] for f in faces)} accepted',flush=True)
    # Severe degradations use known real boxes to isolate SG2 from detector misses.
    for index,(path,(image,found,message)) in enumerate(zip(photos,cached)):
        if not path.stem.endswith('_Front') or not found: continue
        for kind in ('blur','dark','bright','small'):
            changed,face=variant(image,found[0],kind)
            before=changed.copy(); start=time.perf_counter()
            result,pair,roi=processor.process_face(changed,face,0)
            np.testing.assert_array_equal(changed,before)
            ms=(time.perf_counter()-start)*1000
            expected={'blur':'blur','dark':'underexposed','bright':'overexposed','small':'too_small'}[kind]
            key=f'control-{index:03d}-{kind}'
            source_path=run/f'previews/{key}.jpg'; roi_path=run/f'previews/{key}-roi.jpg'
            save_image(source_path,preview(changed,[result])); save_image(roi_path,roi)
            record={'file':path.name,'person':path.stem.rsplit('_',1)[0],'view':'Front',
                    'kind':kind,'expected_reason':expected,'matched':expected in result['rejection_reasons'],
                    'image':source_path.relative_to(result_root).as_posix(),
                    'faces':[dict(result,roi_image=roi_path.relative_to(result_root).as_posix(),aligned_image=None)],
                    'sg2_ms':ms}
            controls.append(record)
    # Parameter study on the same fixed photos, with no threshold fitting.
    comparison=[]
    for label,alternate in [('Standard blur 80',config),('Camera tolerant blur 30',replace(config,min_blur_variance=30))]:
        p=QualityProcessor(alternate,landmarker=processor.landmarker); n=0; reasons=Counter(); stamps=[]
        for image,faces,_ in cached:
            for face in faces:
                t=time.perf_counter(); out,_,_=p.process_face(image,face,0)
                stamps.append((time.perf_counter()-t)*1000); n+=int(out['accepted']); reasons.update(out['rejection_reasons'])
        comparison.append({'name':label,'accepted':n,'rejected':sum(len(f) for _,f,_ in cached)-n,
                           'mean_face_ms':float(np.mean(stamps)),'reasons':dict(reasons),
                           'config':asdict(alternate)})
    # Actual cheap backup: grayscale gates + crop resize, without pose or alignment.
    backup_times=[]; backup_pass=0; backup_controls=0
    for image,faces,_ in cached:
        for face in faces:
            t=time.perf_counter(); x,y,w,h=roi_bounds(face['bbox'],image.shape[1],image.shape[0])
            roi=image[y:y+h,x:x+w]; reasons=hard_reasons(basic_metrics(roi),face['bbox'],config)
            if not reasons:
                cv2.cvtColor(cv2.resize(roi,(112,112)),cv2.COLOR_BGR2RGB); backup_pass+=1
            backup_times.append((time.perf_counter()-t)*1000)
    for path,(image,found,_) in zip(photos,cached):
        if not path.stem.endswith('_Front') or not found:continue
        for kind in ('blur','dark','bright','small'):
            im,face=variant(image,found[0],kind); x,y,w,h=roi_bounds(face['bbox'],im.shape[1],im.shape[0])
            backup_controls+=bool(hard_reasons(basic_metrics(im[y:y+h,x:x+w]),face['bbox'],config))
    comparison.append({'name':'Backup basic gates and resize','accepted':backup_pass,
                       'rejected':sum(len(f) for _,f,_ in cached)-backup_pass,
                       'mean_face_ms':float(np.mean(backup_times)),
                       'controlled_rejections':backup_controls,
                       'limitation':'No landmarks, pose gate or geometric alignment; not equivalent to production SG2.'})
    reasons=Counter(r for m in outputs for f in m['faces'] for r in f['rejection_reasons'])
    counts={'photos':len(photos),'people_labels':len(set(x['person_label'] for x in manifest)),
            'face_observations':sum(len(m['faces']) for m in outputs),
            'accepted':sum(f['accepted'] for m in outputs for f in m['faces']),
            'no_detection_photos':sum(not m['faces'] for m in outputs)}
    counts['rejected']=counts['face_observations']-counts['accepted']
    control_summary={kind:{'n':sum(r['kind']==kind for r in controls),
                    'expected_reason_hits':sum(r['matched'] for r in controls if r['kind']==kind)}
                    for kind in ('blur','dark','bright','small')}
    by_view={view:{'photos':sum(r['view']==view for r in records),
                   'accepted':sum(f['accepted'] for r in records if r['view']==view for f in r['faces']),
                   'faces':sum(len(r['faces']) for r in records if r['view']==view)} for view in ('Front','Left','Right')}
    summary={'date':'2026-10-24','run':run.name,'counts':counts,'by_view':by_view,'reasons':dict(reasons),
             'controls':control_summary,'comparison':comparison,'config':asdict(config),
             'sg2_frame_ms':{'mean':float(np.mean(timings)),'median':float(np.median(timings)),
                              'p95':float(np.percentile(timings,95))},
             'environment':{'python':sys.version,'platform':platform.platform(),'opencv':cv2.__version__,
                            'numpy':np.__version__,'threads':2,'model_sha256':MODEL_SHA256,
                            'model_bytes':(ROOT/'modules/sg2_face_quality/assets/face_landmarks_yunet_2023mar.onnx').stat().st_size},
             'scope':'Windows CPU. Original photos have filename person/view labels, no independent usability/pose ground truth. Controlled transformations are correlated diagnostic probes, not held-out classroom accuracy. SG1-compatible demo detector, real SG2, validating downstream consumer; no recognition or attendance. Timing excludes detector and downstream recognition.'}
    json_write(run/'summary.json',summary); json_write(run/'manifest.json',manifest)
    for filename,items in [('sg1.jsonl',inputs),('sg2.jsonl',outputs)]:
        (run/filename).write_text(''.join(json.dumps(i,allow_nan=False)+'\n' for i in items),encoding='utf-8')
    with (run/'measurements.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f);writer.writerow(['file','person','view','kind','face_index','accepted','quality','reasons','blur_variance','mean_intensity','yaw','pitch','roll','sg2_ms'])
        for r in records+controls:
            for face in r['faces']:
                pose=face['pose'] or {}; metrics=face['metrics'] or {}
                writer.writerow([r['file'],r['person'],r['view'],r['kind'],face['face_index'],face['accepted'],face['quality'],
                    '|'.join(face['rejection_reasons']),metrics.get('blur_variance'),metrics.get('mean_intensity'),
                    pose.get('yaw_deg'),pose.get('pitch_deg'),pose.get('roll_deg'),r['sg2_ms']])
    payload={'summary':summary,'records':records,'controls':controls}
    json_write(result_root/'latest.json',payload)
    (result_root/'data.js').write_text('window.EVALUATION='+json.dumps(payload,allow_nan=False)+';',encoding='utf-8')
    print(json.dumps(summary,indent=2));store.close()


if __name__=='__main__':main()

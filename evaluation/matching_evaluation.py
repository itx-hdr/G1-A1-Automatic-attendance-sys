"""Compare SG02 preprocessing by downstream matching, with blind human labels.

Human development labels may expand enrollment; evaluation labels never do.
Predictions, gallery embeddings and person-level outputs stay in ignored results.
"""
import argparse
from collections import Counter,defaultdict
import hashlib,json,time
from pathlib import Path
import cv2,numpy as np

from classroom_detector import ClassroomDetector
from sg2_face_quality.geometry import align_and_normalize,roi_bounds
from sg2_face_quality.recovery import RecoveryProcessor,plausible_landmarks,gamma_lut,exposure_gamma
from sg2_face_quality.config import QualityConfig
from sg2_face_quality.quality import basic_metrics
from recognition_models import ensure_models,ensure_r50,SFace,MobileFaceNet,ResNet50,unit,match_gallery
from video_evaluation import ROOT,DEFAULT_VIDEO,write_json,sha256_file

VARIANTS=('box_resize','similarity','recovery','clahe','gamma','mild_unsharp','flip_ensemble')


def transform(rgb,variant):
    if variant=='clahe':
        lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB)
        lab[:,:,0]=cv2.createCLAHE(clipLimit=2.,tileGridSize=(4,4)).apply(lab[:,:,0])
        return cv2.cvtColor(lab,cv2.COLOR_LAB2RGB)
    if variant=='mild_unsharp':return cv2.addWeighted(rgb,1.25,cv2.GaussianBlur(rgb,(0,0),1.),-.25,0)
    return rgb


def candidates(image,face,processor,points=None):
    x,y,w,h=roi_bounds(face['bbox'],image.shape[1],image.shape[0]);roi=image[y:y+h,x:x+w]
    resized=cv2.cvtColor(cv2.resize(roi,(112,112)),cv2.COLOR_BGR2RGB)
    result,pair,_=processor.process_face(image,face,0,detector_points=points)
    points=result['landmarks']
    # An alternative may attempt diagnostic alignment even when Standard's
    # native-size/blur gate rejected the crop. Keep that decision separate:
    # interpolation never changes the original evidence or recovery acceptance.
    if points is None and min(face['bbox'][2:])>=24:
        points=processor.landmarker.extract(image,face['bbox'])
    aligned=None
    if points is not None and plausible_landmarks(points,face['bbox'],image.shape):
        try:aligned=align_and_normalize(image,points,QualityConfig())[0]
        except (ValueError,cv2.error):pass
    outputs={'box_resize':resized,'similarity':aligned,'recovery':pair[0] if pair else None,
             'clahe':transform(aligned,'clahe') if aligned is not None else None,
             'mild_unsharp':transform(aligned,'mild_unsharp') if aligned is not None else None,
             'flip_ensemble':aligned,'gamma':None}
    if aligned is not None:
        gamma=exposure_gamma(roi,basic_metrics(roi),QualityConfig())
        outputs['gamma']=cv2.LUT(aligned,gamma_lut(gamma)) if gamma!=1 else aligned
    return outputs,result


def embedded(model,rgb,variant):
    cache_kind='flip_ensemble' if variant=='flip_ensemble' else 'base'
    cache=ROOT/'evaluation/results/embedding_cache'/model.sha256/cache_kind
    key=hashlib.sha256(rgb.tobytes()).hexdigest()
    path=cache/(key+'.npy')
    if path.is_file():return unit(np.load(path,allow_pickle=False))
    legacy=ROOT/'evaluation/results/embedding_cache'/model.sha256/variant/(key+'.npy')
    if legacy.is_file():
        vector=unit(np.load(legacy,allow_pickle=False))
        cache.mkdir(parents=True,exist_ok=True);np.save(path,vector,allow_pickle=False)
        return vector
    vector=model.embed(rgb)
    vector=unit(vector+model.embed(np.ascontiguousarray(rgb[:,::-1]))) if variant=='flip_ensemble' else vector
    cache.mkdir(parents=True,exist_ok=True);np.save(path,vector,allow_pickle=False)
    return vector


def resolve_duplicates(records):
    groups=defaultdict(list)
    for record in records:
        name=record['prediction']['name']
        if name:groups[(record['frame_id'],name)].append(record)
    for group in groups.values():
        for record in sorted(group,key=lambda r:r['prediction']['score'],reverse=True)[1:]:
            record['prediction']=dict(record['prediction'],name=None,reason='duplicate_identity_in_frame')


def summarize(records,truth,enrolled_names,role='evaluation'):
    named=correct=correct_unknown=wrong=unknown=eligible=0
    for record in records:
        if record['prediction']['name']:named+=1
        label=truth.get(record['face_id'])
        # 'Name unknown to the human' is not proof of an out-of-gallery person.
        if not label or label['role']!=role or label['status']!='named':continue
        eligible+=1;pred=record['prediction']['name']
        if label['name'] not in enrolled_names:
            wrong+=int(pred is not None);correct_unknown+=int(pred is None)
        elif pred is None:unknown+=1
        elif pred==label['name']:correct+=1
        else:wrong+=1
    return {'automatic_named_predictions':named,
            'distinct_automatic_names':len(set(r['prediction']['name'] for r in records if r['prediction']['name'])),
            'manually_scorable_evaluation_labels':eligible,'correct_named_matches':correct,
            'correct_unknown_rejections':correct_unknown,'wrong_named_matches':wrong,'known_labeled_as_unknown':unknown}


def leave_one_image_out(vectors,names,scoring,threshold,margin):
    result=Counter({'total_probes':len(vectors),'correct_names':0,'wrong_names':0,'unknown':0,'alignment_unavailable':0})
    for index,vector in enumerate(vectors):
        if vector is None:result['alignment_unavailable']+=1;continue
        keep=[i for i,v in enumerate(vectors) if v is not None and i!=index]
        prediction=match_gallery(vector,np.asarray([vectors[i] for i in keep]),
            [names[i] for i in keep],scoring,threshold,margin)
        result['unknown' if prediction['name'] is None else 'correct_names' if prediction['name']==names[index] else 'wrong_names']+=1
    return dict(result)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video',type=Path,default=DEFAULT_VIDEO)
    parser.add_argument('--original-gallery-only',action='store_true')
    parser.add_argument('--r50',action='store_true',help='Include locally downloaded official ResNet50 comparison')
    parser.add_argument('--r50-full',action='store_true',help='Run all seven R50 variants instead of the two principal baselines; much slower on CPU')
    args=parser.parse_args();cv2.setNumThreads(2)
    results=ROOT/'evaluation/results';task=json.loads((results/'identity_review/task.json').read_text(encoding='utf-8'))
    source_hash=sha256_file(args.video)
    if source_hash!=task['source_sha256']:raise ValueError('Video differs from the manually labeled source')
    label_file=results/'identity_review/human_labels.json'
    label_bytes=label_file.read_bytes() if label_file.exists() else None
    truth=json.loads(label_bytes) if label_bytes is not None else {}
    # Normalize only exact alphanumeric/case equivalents of supplied roster
    # names; never infer aliases or change the saved human labels.
    roster={''.join(c for c in p['name'].casefold() if c.isalnum()):p['name'] for p in task['gallery']}
    truth={key:dict(value,name=roster.get(''.join(c for c in value['name'].casefold() if c.isalnum()),value['name']))
           for key,value in truth.items()}
    label_hash=hashlib.sha256(label_bytes).hexdigest() if label_bytes is not None else None
    sface,mobile=ensure_models();models=[MobileFaceNet(mobile),SFace(sface)]
    if args.r50:
        models.append(ResNet50(ensure_r50()))
    detector=ClassroomDetector(tiled=False);processor=RecoveryProcessor()
    gallery_sources=[];gallery_failures=[]
    for path in sorted((ROOT/'datasets/Database').rglob('*')):
        if path.suffix.lower() not in ('.jpg','.jpeg','.png'):continue
        image=cv2.imread(str(path));faces,_=detector.detect(image)
        if not faces:gallery_failures.append(path.name);continue
        face=faces[0];outputs,result=candidates(image,face,processor,face['landmarks'])
        # Enrollment images are provided labeled views, not classroom quality
        # acceptance. Diagnostic alignment may enroll an inspectable side view.
        if outputs['similarity'] is not None:outputs['recovery']=outputs['similarity']
        gallery_sources.append((path.stem.rsplit('_',1)[0],outputs,'original_photo'))
    cap=cv2.VideoCapture(str(args.video));probes=[];frame_cache={}
    for frame in task['frames']:
        frame_id=frame['frame_id'];cap.set(cv2.CAP_PROP_POS_FRAMES,frame_id);ok,image=cap.read()
        if not ok or round(cap.get(cv2.CAP_PROP_POS_FRAMES))-1!=frame_id:raise RuntimeError('Unverified probe seek')
        frame_cache[frame_id]=image
        for face in frame['faces']:
            outputs,result=candidates(image,{'bbox':face['bbox'],'confidence':.9},processor,face['landmarks'])
            label=truth.get(face['id'])
            if not args.original_gallery_only and label and label['enrollment_allowed']:
                assert face['role']=='development' and label['role']=='development'
                if outputs['similarity'] is not None:outputs['recovery']=outputs['similarity']
                gallery_sources.append((label['name'],dict(outputs),'development_crop'))
            probes.append({'face':face,'outputs':outputs,'quality_result':result})
    cap.release()
    run=results/('matching-'+time.strftime('%Y%m%d-%H%M%S'));run.mkdir(exist_ok=False)
    private=[];summaries=[];started=time.perf_counter()
    for model in models:
        variants=VARIANTS if model.name!='ResNet50' or args.r50_full else ('box_resize','similarity')
        for variant in variants:
            gallery_features=[];gallery_labels=[]
            for name,outputs,source in gallery_sources:
                rgb=outputs[variant]
                if rgb is not None:
                    gallery_features.append(embedded(model,rgb,variant));gallery_labels.append(name)
            matrix=np.asarray(gallery_features,np.float32)
            embeddings={}
            for probe in probes:
                rgb=probe['outputs'][variant]
                if rgb is not None:embeddings[probe['face']['id']]=embedded(model,rgb,variant)
            for scoring in ('centroid','multi_view_max'):
                photo_vectors=[];photo_names=[]
                for name,outputs,source in gallery_sources:
                    if source!='original_photo':continue
                    photo_names.append(name)
                    photo_vectors.append(embedded(model,outputs[variant],variant) if outputs[variant] is not None else None)
                photo_result=leave_one_image_out(photo_vectors,photo_names,scoring,model.threshold,model.margin)
                records=[]
                for probe in probes:
                    face=probe['face'];vector=embeddings.get(face['id'])
                    prediction=match_gallery(vector,matrix,gallery_labels,scoring,model.threshold,model.margin) if vector is not None else {
                        'name':None,'candidate':None,'score':None,'margin':None,'reason':'quality_or_alignment_unavailable'}
                    record={'face_id':face['id'],'role':face['role'],'frame_id':face['frame_id'],
                            'face_index':face['face_index'],'model':model.name,'variant':variant,
                            'gallery_scoring':scoring,'prediction':prediction}
                    records.append(record);private.append(record)
                resolve_duplicates(records)
                evaluation=[r for r in records if r['role']=='evaluation']
                summaries.append({'model':model.name,'variant':variant,'scoring':scoring,
                    'gallery_identities':len(set(gallery_labels)),'gallery_samples':len(gallery_labels),
                    'evaluation_observations':len(evaluation),'threshold':model.threshold,'margin':model.margin,
                    'original_photo_leave_one_image_out':dict(photo_result),
                    **summarize(evaluation,truth,set(gallery_labels)),
                    'original_gallery_video_label_check':summarize([r for r in records if r['role']=='development'],truth,set(gallery_labels),role='development') if args.original_gallery_only else None})
            print(json.dumps({'model':model.name,'preprocessing':variant,'completed':True}),flush=True)
    label_counts=Counter(label['role']+':'+label['status'] for label in truth.values())
    summary={'status':'completed','run':run.name,'original_gallery_identities':20,
        'source_video_sha256':source_hash,
        'comparison_version':'matching-comparison-v2',
        'unfiltered_alignment_retry_min_native_side':24,
        'gallery_mode':'original_photos_only' if args.original_gallery_only else 'photos_plus_named_development_crops',
        'gallery_identity_count':len(set(name for name,_,_ in gallery_sources)),
        'gallery_sources':dict(Counter(source for _,_,source in gallery_sources)),
        'original_gallery_detection_failures':len(gallery_failures),'label_snapshot_sha256':label_hash,
        'human_label_counts':dict(label_counts),'compared_settings':len(summaries),'settings':summaries,
        'models':[{'name':m.name,'sha256':m.sha256,'threshold':m.threshold,'margin':m.margin} for m in models],
        'wall_seconds':time.perf_counter()-started,
        'limits':['42 evaluation observations are detections, not a complete manual face count.',
          'Only human development labels may expand gallery; evaluation labels are never enrolled.',
          'This is a same-recording development comparison, not independent-session accuracy.',
          'Named prediction counts alone are not correct matches. Prioritize correct assignments and explicit Unknown; no fixed naming quota applies.',
          'SFace threshold0.363 is a published benchmark starting point; Mobile0.65/margin0.08 are team defaults, not calibrated equivalence.',
          'Max-view and multiple preprocessing hypotheses can increase false matches; operating points need labeled validation.',
          'Resize/CLAHE/unsharp experiments bypass some Standard gates to measure downstream impact, not to claim missing detail is restored.',
          'Model/gallery embeddings, labels, predictions and names remain local; only anonymous aggregates may be published.']}
    if not args.original_gallery_only:
        for candidate in sorted(results.glob('matching-*/summary.json'),reverse=True):
            reference=json.loads(candidate.read_text(encoding='utf-8'))
            if (reference.get('gallery_mode')=='original_photos_only' and
                    reference.get('comparison_version')=='matching-comparison-v2' and
                    reference.get('label_snapshot_sha256')==label_hash and reference.get('models')==summary['models']):
                summary['original_dataset_reference']={'run':reference['run'],'settings':reference['settings'],
                    'scope':'Original photos only matched to human-named development observations; no video enrollment in this check.'}
                break
    write_json(run/'summary.json',summary);write_json(run/'private_predictions.json',private)
    write_json(run/'label_snapshot.json',truth)
    payload={'summary':summary,'predictions':private,'task':task,'labels':truth}
    write_json(results/'matching_latest.json',payload)
    (results/'matching_data.js').write_text('window.SG02_MATCHING='+json.dumps(payload,allow_nan=False)+';',encoding='utf-8')
    write_json(results/'matching_summary_latest.json',summary)
    # Whitelisted aggregate report: no names, per-face predictions or embeddings.
    write_json(ROOT/'documentation/SG02_Matching_Comparison_Summary.json',summary)
    print(json.dumps({'status':'completed','settings':len(summaries),'label_counts':dict(label_counts),'run':run.name}),flush=True)


if __name__=='__main__':main()

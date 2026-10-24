"""Prepare blind local identity labels; evaluation labels never enroll faces."""
import json
from pathlib import Path
import cv2,numpy as np
from video_evaluation import ROOT,DEFAULT_VIDEO,image_write,write_json


def main():
    results=ROOT/'evaluation/results'
    recovered=json.loads((results/'recovery_latest.json').read_text(encoding='utf-8'))
    run=results/recovered['summary']['run']
    metrics=json.loads((run/'frame_metrics.json').read_text())
    before=[row for row in metrics if row['frame_id']<11250]
    after=[row for row in metrics if row['frame_id']>16875]
    # Choose by detection count/time only, before viewing identity predictions.
    development=next((row for row in before if row['faces']>=40),max(before,key=lambda row:row['faces']))
    evaluation=next((row for row in after if row['faces']>=40),max(after,key=lambda row:row['faces']))
    selected={development['frame_id']:'development',evaluation['frame_id']:'evaluation'}
    records={key:[] for key in selected}
    for line in (run/'private_diagnostics.jsonl').open(encoding='utf-8'):
        row=json.loads(line)
        if row['frame_id'] in selected:records[row['frame_id']].append(row['baseline'])
    target=results/'identity_review';target.mkdir(exist_ok=True)
    if (target/'task.json').exists():
        print('Existing review task preserved; labels not reset.');return
    gallery=[]
    for index,path in enumerate(sorted((ROOT/'datasets/Database').rglob('*_Front.*'))):
        image=cv2.imread(str(path));assert image is not None
        h,w=image.shape[:2];scale=min(1.,320/max(h,w))
        saved=target/'gallery'/f'person-{index:02d}.jpg'
        image_write(saved,cv2.resize(image,(round(w*scale),round(h*scale))))
        gallery.append({'name':path.stem.rsplit('_',1)[0],'image':saved.relative_to(ROOT/'evaluation').as_posix()})
    cap=cv2.VideoCapture(str(DEFAULT_VIDEO));frames=[]
    try:
        for frame_id,role in selected.items():
            cap.set(cv2.CAP_PROP_POS_FRAMES,frame_id);ok,image=cap.read()
            assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))-1==frame_id
            display=image.copy();faces=[];height,width=image.shape[:2]
            for old in records[frame_id]:
                index=old['face_index'];x,y,w,h=old['roi_bbox']
                face_id=f'{role}-{frame_id}-{index}'
                path=target/'faces'/(face_id+'.png');image_write(path,image[y:y+h,x:x+w])
                a,b=max(0,x-w),max(0,y-h)
                c,d=min(width,x+2*w),min(height,y+2*h)
                context=target/'faces'/(face_id+'-context.png');image_write(context,image[b:d,a:c])
                faces.append({'id':face_id,'face_index':index,'role':role,'frame_id':frame_id,
                    'bbox':old['bbox'],'landmarks':old['landmarks'],'width':w,'height':h,
                    'crop':path.relative_to(ROOT/'evaluation').as_posix(),
                    'context':context.relative_to(ROOT/'evaluation').as_posix()})
                cv2.rectangle(display,(x,y),(x+w,y+h),(30,210,240),2)
                cv2.putText(display,str(index),(x,max(18,y-4)),cv2.FONT_HERSHEY_SIMPLEX,.55,(0,60,230),2)
            overview=target/f'{role}.jpg';image_write(overview,cv2.resize(display,(1600,900)))
            frames.append({'role':role,'frame_id':frame_id,'timestamp_seconds':frame_id/25,
                           'image':overview.relative_to(ROOT/'evaluation').as_posix(),'faces':faces})
    finally:cap.release()
    task={'version':1,'source_sha256':recovered['summary']['source']['sha256'],
          'existing_gallery_count':len(gallery),'gallery':gallery,'frames':frames,
          'instructions':'Development named crops may enroll people; evaluation labels only score matching. Same-session diagnostic split, not independent-session validation.'}
    write_json(target/'task.json',task)
    print(json.dumps({'gallery':len(gallery),'review_frames':[(f['role'],f['frame_id'],len(f['faces'])) for f in frames]}))


if __name__=='__main__':main()

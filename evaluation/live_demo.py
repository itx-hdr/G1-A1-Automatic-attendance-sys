"""User-operated webcam/video demo. No camera recording or identity recognition."""
import argparse
from pathlib import Path
import json
import time
import cv2
import numpy as np
from adapter import Detector
from sg2_face_quality.config import QualityConfig
from sg2_face_quality.quality import QualityProcessor

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--camera',type=int,default=0);p.add_argument('--video',type=Path)
    p.add_argument('--probe',action='store_true');p.add_argument('--tolerant',action='store_true')
    p.add_argument('--recovery',action='store_true',help='Use opt-in camera quality/alignment recovery')
    p.add_argument('--tiled',action='store_true',help='Use slower full-view plus overlapping-tile demo detector')
    a=p.parse_args();cv2.setNumThreads(2)
    cap=cv2.VideoCapture(str(a.video)) if a.video else cv2.VideoCapture(a.camera,cv2.CAP_DSHOW)
    if not cap.isOpened():
        raise SystemExit('Camera/video could not open. Try camera index 1, close apps using the camera, check privacy settings, or use --video path.')
    config=QualityConfig(min_blur_variance=30 if a.tolerant else 80)
    if a.recovery:
        from sg2_face_quality.recovery import RecoveryProcessor
        processor=RecoveryProcessor()
        config=processor.config
    else:
        processor=QualityProcessor(config)
    if a.tiled:
        from classroom_detector import ClassroomDetector
        detector=ClassroomDetector()
    else:
        detector=Detector()
    frames=0;first=time.perf_counter()
    try:
        while True:
            ok,image=cap.read()
            if not ok:
                if frames==0:raise SystemExit('Capture opened but returned no frames')
                break
            frames+=1
            if a.probe:
                print(json.dumps({'capture_opened':True,'decoded_frames':frames,'width':image.shape[1],
                    'height':image.shape[0],'camera_index':a.camera,'scope':'Windows camera path only. No Jetson readiness claim.'}))
                if frames>=3:break
                continue
            faces,_=detector.detect(image);aligned=[];display=image.copy()
            for index,face in enumerate(faces):
                if a.recovery:
                    result,pair,_=processor.process_face(image,face,index,detector_points=face.get('landmarks'))
                else:
                    result,pair,_=processor.process_face(image,face,index)
                x,y,w,h=[round(v) for v in face['bbox']]
                color=(60,210,80) if result['accepted'] else (40,50,240)
                cv2.rectangle(display,(x,y),(x+w,y+h),color,2)
                label=f'ACCEPT Q={result["quality"]:.2f}' if result['accepted'] else ','.join(result['rejection_reasons'])
                cv2.putText(display,label,(x,max(20,y-8)),cv2.FONT_HERSHEY_SIMPLEX,.5,color,2)
                if pair is not None:aligned.append(cv2.cvtColor(pair[0],cv2.COLOR_RGB2BGR))
            cv2.putText(display,f'SG2 {"RECOVERY exploratory" if a.recovery else "Standard"} CPU | Q or Esc exits',
                        (15,25),cv2.FONT_HERSHEY_SIMPLEX,.6,(230,230,230),2)
            h,w=image.shape[:2];scale=min(1.,1100/w)
            cv2.imshow('SG02 Live Quality Demo',cv2.resize(display,(round(w*scale),round(h*scale))))
            if aligned:cv2.imshow('Accepted aligned RGB faces',np.hstack(aligned[:8]))
            if cv2.waitKey(1)&255 in (ord('q'),27):break
    finally:
        cap.release();cv2.destroyAllWindows()


if __name__=='__main__':main()

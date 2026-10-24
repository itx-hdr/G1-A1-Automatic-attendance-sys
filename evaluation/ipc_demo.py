"""Three-process SG1-compatible photo replay -> real SG2 -> validating SG3 input consumer."""
import argparse
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
import numpy as np
import cv2
import zmq
from sg2_face_quality.protocol import validate_output
from sg2_face_quality.storage import load_artifact

ROOT=Path(__file__).resolve().parents[1]


def address():
    with socket.socket() as s:
        s.bind(('127.0.0.1',0)); return f'tcp://127.0.0.1:{s.getsockname()[1]}'


def consume(args):
    counts={'frames':0,'faces':0,'accepted':0,'rejected':0,'tensors_verified':0}
    paths=set()
    with zmq.Context() as ctx:
        with ctx.socket(zmq.PULL) as sock:
            sock.setsockopt(zmq.LINGER,0);sock.setsockopt(zmq.RCVTIMEO,30000)
            sock.connect(args.endpoint)
            for expected in range(args.frames):
                m=sock.recv_json();validate_output(m)
                assert m['frame_id']==expected
                assert m['processor']['mode']=='quality'
                assert m['input_status']=='ok'
                counts['frames']+=1
                original=np.load(m['source_frame']['path'],allow_pickle=False)
                for f in m['faces']:
                    counts['faces']+=1
                    if not f['accepted']:
                        counts['rejected']+=1;assert f['tensor'] is None;continue
                    counts['accepted']+=1
                    rgb=load_artifact(f['aligned_face'],args.artifacts)
                    tensor=load_artifact(f['tensor'],args.artifacts)
                    assert tensor.shape==(3,112,112) and tensor.dtype==np.float32
                    np.testing.assert_allclose(tensor,(rgb.astype(np.float32)-127.5).transpose(2,0,1)/127.5,atol=1e-7)
                    expected_rgb=cv2.cvtColor(cv2.warpAffine(original,np.array(f['alignment']['matrix']),
                        (112,112),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0),cv2.COLOR_BGR2RGB)
                    np.testing.assert_array_equal(rgb,expected_rgb)
                    counts['tensors_verified']+=1
                    for k in ('aligned_face','tensor'):
                        assert f[k]['path'] not in paths;paths.add(f[k]['path'])
    args.report.write_text(json.dumps({'status':'passed','counts':counts,
        'scope':'Real SG2 across 3 processes, archived files, deterministic PUSH/PULL. Upstream photo replay adapter and downstream validation fixture; not team SG1/SG3 integration, recognition accuracy, or live-lease throughput.'},indent=2),encoding='utf-8')


def run():
    data=json.loads((ROOT/'evaluation/results/latest.json').read_text())
    run_root=ROOT/'evaluation/results'/data['summary']['run']
    sources=[json.loads(l) for l in (run_root/'sg1.jsonl').read_text().splitlines()]
    out=ROOT/'evaluation/results'/('ipc-'+time.strftime('%Y%m%d-%H%M%S'));out.mkdir()
    upstream,downstream=address(),address()
    while upstream==downstream:downstream=address()
    artifacts=out/'faces';children=[];logs=[]
    try:
        with zmq.Context() as ctx:
            with ctx.socket(zmq.PUSH) as sender:
                sender.setsockopt(zmq.LINGER,5000);sender.setsockopt(zmq.SNDTIMEO,30000);sender.bind(upstream)
                consumer_log=(out/'consumer.log').open('w');logs.append(consumer_log)
                consumer=subprocess.Popen([sys.executable,__file__,'--consume','--endpoint',downstream,
                    '--frames',str(len(sources)),'--artifacts',str(artifacts),'--report',str(out/'report.json')],
                    stdout=consumer_log,stderr=subprocess.STDOUT);children.append(consumer)
                processor_log=(out/'sg2.log').open('w');logs.append(processor_log)
                processor=subprocess.Popen([sys.executable,'-m','sg2_face_quality','serve','--input-pattern','pull',
                    '--input-endpoint',upstream,'--frame-root',str(run_root/'frames'),'--publish',
                    '--output-pattern','push','--output-endpoint',downstream,'--artifact-dir',str(artifacts),
                    '--archive-artifacts','--max-frames',str(len(sources)),'--idle-timeout','30',
                    '--profile',str(out/'profile.json'),'--output',str(out/'sg2.jsonl')],
                    stdout=processor_log,stderr=subprocess.STDOUT);children.append(processor)
                for s in sources:sender.send_json(s)
                for child in children:
                    if child.wait(timeout=90):raise RuntimeError(f'Process failed. Read {out}')
        report=json.loads((out/'report.json').read_text());report['path']=out.name
        (ROOT/'evaluation/results/ipc_latest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps(report,indent=2))
    finally:
        for child in children:
            if child.poll() is None:child.terminate();child.wait(timeout=10)
        for log in logs:log.close()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--consume',action='store_true')
    p.add_argument('--endpoint');p.add_argument('--frames',type=int);p.add_argument('--artifacts',type=Path)
    p.add_argument('--report',type=Path);a=p.parse_args()
    consume(a) if a.consume else run()

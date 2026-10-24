"""Local-only blind label collection with atomic saves and a revision log."""
import argparse
from datetime import datetime,timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import json,os
from pathlib import Path
import threading
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'results/identity_review'


def validated_label(value,face_map):
    if not isinstance(value,dict) or set(value)!={'face_id','status','name'}:
        raise ValueError('Expected face_id, status and name')
    face_id=value['face_id'];status=value['status'];name=value['name']
    if face_id not in face_map or status not in ('named','unknown','unclear','not_face'):
        raise ValueError('Unknown face or label status')
    if not isinstance(name,str) or len(name)>80 or any(ord(c)<32 for c in name):
        raise ValueError('Invalid name')
    name=' '.join(name.strip().split())
    if (status=='named')!=bool(name):
        raise ValueError('Named faces require a name; other statuses require an empty name')
    face=face_map[face_id]
    return {'face_id':face_id,'status':status,'name':name,'role':face['role'],
            'frame_id':face['frame_id'],'face_index':face['face_index'],
            'enrollment_allowed':face['role']=='development' and status=='named',
            'updated_at':datetime.now(timezone.utc).isoformat()}


class LabelStore:
    def __init__(self,folder,task):
        self.folder=Path(folder);self.folder.mkdir(parents=True,exist_ok=True)
        self.face_map={face['id']:face for frame in task['frames'] for face in frame['faces']}
        self.lock=threading.Lock();self.path=self.folder/'human_labels.json'
        self.labels=json.loads(self.path.read_text(encoding='utf-8')) if self.path.exists() else {}

    def snapshot(self):
        with self.lock:return dict(self.labels)

    def save(self,value):
        label=validated_label(value,self.face_map)
        with self.lock:
            revision={'previous':self.labels.get(label['face_id']),'new':label}
            updated=dict(self.labels);updated[label['face_id']]=label
            temporary=self.path.with_suffix('.tmp')
            temporary.write_text(json.dumps(updated,indent=2,ensure_ascii=False),encoding='utf-8')
            os.replace(temporary,self.path)
            with (self.folder/'label_revisions.jsonl').open('a',encoding='utf-8') as log:
                log.write(json.dumps(revision,ensure_ascii=False)+'\n')
            self.labels=updated
        return label


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8870);args=parser.parse_args()
    task=json.loads((DATA/'task.json').read_text(encoding='utf-8'))
    store=LabelStore(DATA,task);authority=f'127.0.0.1:{args.port}'
    class Handler(SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
        def list_directory(self,path):self.send_error(403,'Directory listing disabled')
        def respond(self,status,value):
            data=json.dumps(value,ensure_ascii=False).encode('utf-8')
            self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8')
            self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store')
            self.end_headers();self.wfile.write(data)
        def do_GET(self):
            if self.headers.get('Host')!=authority:return self.send_error(403)
            route=urlsplit(self.path).path
            if route=='/api/task':return self.respond(200,task)
            if route=='/api/labels':return self.respond(200,store.snapshot())
            if route=='/':self.path='/identity_review.html'
            return super().do_GET()
        def do_POST(self):
            if self.headers.get('Host')!=authority or self.headers.get('Origin')!=f'http://{authority}':
                return self.respond(403,{'error':'Only the local review page may save labels'})
            if urlsplit(self.path).path!='/api/labels':return self.respond(404,{'error':'Unknown endpoint'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=4096 or self.headers.get('Content-Type')!='application/json':
                    raise ValueError('Expected a small JSON label')
                value=json.loads(self.rfile.read(length));label=store.save(value)
            except (ValueError,TypeError,KeyError) as error:return self.respond(400,{'error':str(error)})
            return self.respond(200,{'saved':label})
    server=ThreadingHTTPServer(('127.0.0.1',args.port),partial(Handler,directory=str(ROOT)))
    print(f'Local identity review: http://{authority}/',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()


if __name__=='__main__':main()

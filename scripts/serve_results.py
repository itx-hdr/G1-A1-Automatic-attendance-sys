"""Serve only evaluation evidence on localhost, excluding the source and environment."""
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8768);a=p.parse_args()
root=Path(__file__).resolve().parents[1]/'evaluation'
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,format,*args):
        pass  # pythonw has no stderr; default HTTP logging would break requests.
server=ThreadingHTTPServer(('127.0.0.1',a.port),partial(QuietHandler,directory=str(root)))
print(f'SG02 viewer: http://127.0.0.1:{a.port}/',flush=True)
try:server.serve_forever()
except KeyboardInterrupt:pass
finally:server.server_close()

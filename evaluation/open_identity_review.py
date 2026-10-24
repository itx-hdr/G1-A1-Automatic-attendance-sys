"""User launcher for the local identity review service."""
from pathlib import Path
import subprocess,sys,time,urllib.request,webbrowser
root=Path(__file__).resolve().parent
url='http://127.0.0.1:8870/'
def ready():
    try:
        with urllib.request.urlopen(url+'api/task',timeout=1) as response:return response.status==200
    except OSError:return False
if not ready():
    subprocess.run([sys.executable,str(root/'prepare_identity_review.py')],check=True)
    subprocess.Popen([sys.executable,str(root/'identity_review_server.py')],
                     creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for _ in range(30):
        if ready():break
        time.sleep(.2)
    else:raise SystemExit('Review server could not start. Check whether port8870 is already used.')
webbrowser.open(url)

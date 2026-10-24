"""Pinned local downstream evaluators for SG02; not a production SG03 module."""
import hashlib,json,urllib.request,zipfile,io
from pathlib import Path
import cv2,numpy as np

MODEL_DIR=Path(__file__).resolve().parent/'results/models'
SFACE_SHA='0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79'
MOBILE_RAW_SHA='9cc6e4a75f0e2bf0b1aed94578f144d15175f357bdc05e815e5c4a02b319eb4f'
MOBILE_PREPARED_SHA='99f07803db1a1467b78a544edd7e4667d0a842cfa36a87a2f8dac8e7cc256363'
R50_SHA='4c06341c33c2ca1f86781dab0e829f88ad5b64be9fba56e56bc9ebdefc619e43'


def download(url,maximum):
    request=urllib.request.Request(url,headers={'User-Agent':'SG02-downstream-evaluation'})
    with urllib.request.urlopen(request,timeout=60) as response:data=response.read(maximum+1)
    if len(data)>maximum:raise ValueError('Model exceeds bounded download size')
    return data


def ensure_models():
    MODEL_DIR.mkdir(parents=True,exist_ok=True)
    sface=MODEL_DIR/'sface_2021dec.onnx'
    if not sface.exists() or hashlib.sha256(sface.read_bytes()).hexdigest()!=SFACE_SHA:
        data=download('https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx',40_000_000)
        if hashlib.sha256(data).hexdigest()!=SFACE_SHA:raise ValueError('SFace checksum mismatch')
        sface.write_bytes(data)
    mobile=MODEL_DIR/'mobilefacenet_w600k.onnx'
    if not mobile.exists() or hashlib.sha256(mobile.read_bytes()).hexdigest() not in (MOBILE_RAW_SHA,MOBILE_PREPARED_SHA):
        data=download('https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_sc.zip',40_000_000)
        if hashlib.sha256(data).hexdigest()!='57d31b56b6ffa911c8a73cfc1707c73cab76efe7f13b675a05223bf42de47c72':
            raise ValueError('Official MobileFaceNet archive checksum mismatch')
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            raw=archive.read('w600k_mbf.onnx')
        if hashlib.sha256(raw).hexdigest()!=MOBILE_RAW_SHA:raise ValueError('MobileFaceNet checksum mismatch')
        mobile.write_bytes(raw)
    return sface,mobile


def ensure_r50():
    """Fingerprints pinned after the first official-release download/inspection."""
    path=MODEL_DIR/'w600k_r50.onnx'
    if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=R50_SHA:
        url='https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip'
        data=download(url,400_000_000)
        if hashlib.sha256(data).hexdigest()!='80ffe37d8a5940d59a7384c201a2a38d4741f2f3c51eef46ebb28218a7b0ca2f':
            raise ValueError('Official R50 archive differs from recorded fingerprint')
        with zipfile.ZipFile(io.BytesIO(data)) as archive:raw=archive.read('w600k_r50.onnx')
        if hashlib.sha256(raw).hexdigest()!=R50_SHA:raise ValueError('R50 model fingerprint mismatch')
        path.write_bytes(raw)
    return path


def unit(vector):
    vector=np.asarray(vector,np.float32).reshape(-1)
    norm=float(np.linalg.norm(vector))
    if not np.isfinite(vector).all() or norm<=1e-8:raise ValueError('Invalid embedding')
    return vector/norm


class SFace:
    name='SFace';threshold=.363;margin=.08
    def __init__(self,path):
        self.net=cv2.FaceRecognizerSF.create(str(path),'')
        self.sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest()
    def embed(self,rgb):
        # OpenCV feature() swaps BGR to RGB internally; the graph contains its
        # own scaling. Do not feed the normalized SG02 tensor a second time.
        return unit(self.net.feature(cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR)))


class MobileFaceNet:
    name='MobileFaceNet';threshold=.65;margin=.08
    def __init__(self,path):
        import onnxruntime as ort
        options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
        self.session=ort.InferenceSession(str(path),sess_options=options,providers=['CPUExecutionProvider'])
        self.input=self.session.get_inputs()[0].name
        self.sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest()
    def embed(self,rgb):
        tensor=np.ascontiguousarray(((rgb.astype(np.float32)-127.5)/127.5).transpose(2,0,1)[None])
        return unit(self.session.run(None,{self.input:tensor})[0])


class ResNet50(MobileFaceNet):
    """Larger official W600K backbone, same RGB112/512-D input/output family."""
    name='ResNet50';threshold=.45;margin=.08


def match_gallery(vector,features,labels,mode='centroid',threshold=.65,margin=.08):
    identities=sorted(set(labels))
    if not identities:return {'name':None,'candidate':None,'score':None,'margin':None,'reason':'empty_gallery'}
    labels=np.asarray(labels)
    scores=[]
    for name in identities:
        samples=features[labels==name]
        # Keep a single fixed scoring rule per experiment. Max-view scoring has
        # a multiple-comparison cost and needs its own threshold validation.
        score=float(vector@unit(samples.mean(axis=0))) if mode=='centroid' else float(np.max(samples@vector))
        scores.append((score,name))
    scores.sort(reverse=True);score,name=scores[0]
    gap=score-scores[1][0] if len(scores)>1 else 1.
    reason='below_threshold' if score<threshold else 'ambiguous' if gap<margin else 'matched'
    return {'name':name if reason=='matched' else None,'candidate':name,'score':score,'margin':gap,'reason':reason}

# AI assistance and open-source disclosure

OpenAI **ChatGPT / Codex** assisted with the existing implementation/evaluation
tooling and with this submission's documentation, source selection, checks
and demo production. Existing inherited code is not claimed as exclusively
AI-written or exclusively student-written. File-level copied-source SHA256
values are in SOURCE_MANIFEST.json. Members must review all submitted code.

| Component | Use | Upstream / license |
|---|---|---|
| OpenCV | Image operations, Laplacian, YuNet DNN inference, SQPnP, affine warp | https://github.com/opencv/opencv - Apache-2.0 (4.x) |
| NumPy | Vectorized statistics and RGB CHW tensors | https://github.com/numpy/numpy - BSD-3-Clause |
| PyZMQ | ZeroMQ IPC bindings | https://github.com/zeromq/pyzmq - BSD-3-Clause; bundled libzmq has its own notices |
| jsonschema | V1 JSON contract validation | https://github.com/python-jsonschema/jsonschema - MIT |
| OpenCV Zoo YuNet March 2023 | Pretrained five-point face landmarks; no training here | https://github.com/opencv/opencv_zoo/tree/f12e12798e8314f7c074a6656816c048dcc95b7a/models/face_detection_yunet - MIT |

YuNet SHA256: `8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4`.
Its license is preserved at
[yunet.LICENSE](code/modules/sg2_face_quality/sg2_face_quality/yunet.LICENSE).
Upstream packages and their transitive dependencies retain their own licenses.
MediaPipe was researched previously; it is not executed or included here.
No borrowed code/model is represented as a trained subgroup model.

New video production uses Pillow for layout and FFmpeg for H.264 encoding.
The video presents actual run outputs and clearly distinguishes the recorded
demonstration from the historical midterm presentation. No generated face
image, synthetic identity claim or fabricated benchmark is used.

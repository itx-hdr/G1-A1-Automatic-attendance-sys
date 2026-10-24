@echo off
start "" "%~dp0evaluation\index.html"
if exist "%~dp0evaluation\results\video_data.js" start "" "%~dp0evaluation\video.html"
start "" "%~dp0documentation\SG02_Week8_Evaluation_Guide.pdf"
start "" "%~dp0documentation\SG02_Algorithms_Explained.pdf"
start "" "%~dp0documentation\SG02_Classroom_Video_Report.pdf"
start "" "%~dp0documentation\SG02_Data_and_Readiness_Plan.pdf"
start "" "%~dp0"
if exist "%LocalAppData%\Programs\Microsoft VS Code\Code.exe" start "" "%LocalAppData%\Programs\Microsoft VS Code\Code.exe" --new-window "%~dp0SG02.code-workspace" "%~dp0README.md" "%~dp0modules\sg2_face_quality\sg2_face_quality\quality.py" "%~dp0modules\sg2_face_quality\sg2_face_quality\geometry.py" "%~dp0evaluation\run_evaluation.py"

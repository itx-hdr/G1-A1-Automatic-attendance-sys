SG-02 (Evaluation) - OPEN THIS FIRST
Prepared 27 October 2026 for the Week 8 evaluation.

1. Double-click START_EVALUATION.cmd. The local page opens with saved results.
2. Click Run saved-input demo to execute the real code again (about 14 seconds on this laptop; timing varies).
3. Review a front photo, a rejected side view, the classroom frame and four controls. Compare all three methods.
4. Double-click RUN_CHECKS.cmd or use the page button. Open the readable test report.
5. Double-click OPEN_CODE.cmd to explain the entry point, quality, recovery, alignment, normalization and backup.
6. Open Reports/Evaluation_Quick_Guide.pdf and Reports/Week8_Checklist.html. Original criteria are included.

VIEWABLE INPUTS: Inputs/Examples has JPG/PNG images; Inputs/Enrollment_Photos has all 60 original JPEGs; Inputs/Video has the original classroom MP4. Inputs/Photo_Gallery.html opens the photos as a gallery.
VIEWABLE OUTPUTS: index.html provides before/after images and reasons. Outputs/Results.html, Outputs/Checks.html and Metrics.csv are readable. Accepted alignments, original crops, diagnostic previews and annotated frames are PNG/JPG. Outputs/Before_After_Recovery.png is a comparison strip after a fresh run.
MACHINE DATA: .runtime contains NPY/JSONL files needed for the V1 interface. These are technical artifacts, not what you need to open to show the demo. SG03_Handoff contains a private output ZIP and instructions for its consumer.

MAIN CODE: Code/run_demo.py orchestrates the real SG02 module at Code/modules/sg2_face_quality. It compares Standard, recovery and an explicit basic resize backup. Code/evaluation contains supporting comparison and regression sources. Only the entry points listed above are needed for this demonstration. The old full-dataset helpers are retained as source references; their historic entry commands are not the evaluation launchers.

NEW INDEPENDENT ENVIRONMENT: .venv is installed for this folder; the small pinned YuNet model is included. No internet or webcam is needed for the prepared demo. SETUP_ENV.cmd rebuilds a missing environment using an available compatible Python and network access. This Windows runtime is not portable to Jetson; use the separate Jetson dependency notes/install pack.

RUBRIC: A (15) - working PC demo, primary+backup, V1, results/limitations. B (10) - show actual current repository/board/owners and genuine coordination. C (5) - show actual team Jetson boot/stack/camera evidence. The Team_Evidence directory lists missing shared evidence; no board status, meeting or hardware success is fabricated.

COUNTS: 11 curated image inputs: six photos, one classroom frame, four correlated severe controls; 43 repeated face observations. Standard 10 accepted, recovery 19, basic backup 24 passes in the prepared run. These are quality decisions, not identity/attendance accuracy. Larger historical studies are separate. No fixed naming quota applies.

The original SG-02 and SG-02 (New) folders remain available. This folder contains private student imagery; keep it local or share only with your team.

Current presentation update (27 October): viewer port 8893; Reports/Current_Team_Compatibility.html contains the current team-contract check. RUN_QUALITY_CHECKS.cmd runs the 33 quality-only checks; RUN_TEAM_COMPATIBILITY.cmd verifies the retained main snapshot. See Reports/Presentation_Run_Order.html for the current evaluation run order.

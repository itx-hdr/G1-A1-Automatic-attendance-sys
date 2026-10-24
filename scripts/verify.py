from pathlib import Path
import json
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'evaluation'))
suite=unittest.TestSuite()
suite.addTests(unittest.defaultTestLoader.discover(str(ROOT/'modules/sg2_face_quality/tests')))
suite.addTests(unittest.defaultTestLoader.discover(str(ROOT/'evaluation'),pattern='test_*.py'))
out=ROOT/'evaluation/results';out.mkdir(exist_ok=True,parents=True)
with (out/'unit_tests.log').open('w',encoding='utf-8') as log:
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
report={'status':'passed' if result.wasSuccessful() else 'failed','tests_run':result.testsRun,
        'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),
        'scope':'SG2 unit, geometry, storage, schema, mock IPC, supplied-photo real-model regression, recovery, label persistence/separation and matching-count/cache correctness tests. This is correctness evidence, not classroom accuracy.'}
(out/'unit_tests.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
raise SystemExit(0 if result.wasSuccessful() else 1)

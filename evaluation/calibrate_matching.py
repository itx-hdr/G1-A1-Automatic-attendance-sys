"""Explore operating points on human development labels, never claim test accuracy."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from matching_evaluation import resolve_duplicates,summarize
from video_evaluation import ROOT,write_json


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--original-run',type=Path,required=True)
    p.add_argument('--expanded-run',type=Path);a=p.parse_args()
    baseline=json.loads((a.original_run/'summary.json').read_text())
    assert baseline['gallery_mode']=='original_photos_only'
    records=json.loads((a.original_run/'private_predictions.json').read_text())
    truth=json.loads((a.original_run/'label_snapshot.json').read_text())
    task=json.loads((ROOT/'evaluation/results/identity_review/task.json').read_text())
    intended_names={x['name'] for x in task['gallery']}
    groups=defaultdict(list)
    for r in records:
        if r['role']=='development':groups[(r['model'],r['variant'],r['gallery_scoring'])].append(r)
    trials=[]
    for (model,variant,scoring),items in groups.items():
        for threshold in (.20,.25,.30,.35,.363,.40,.45,.50,.55,.60,.65,.70):
            for margin in (0.,.04,.08,.12):
                proposals=[]
                for r in items:
                    old=r['prediction'];match=(old['candidate'] is not None and old['score']>=threshold and old['margin']>=margin)
                    proposals.append(dict(r,prediction=dict(old,name=old['candidate'] if match else None)))
                resolve_duplicates(proposals)
                trials.append({'model':model,'variant':variant,'scoring':scoring,'threshold':threshold,'margin':margin,
                    **summarize(proposals,truth,intended_names,role='development')})
    zero_wrong=[r for r in trials if r['wrong_named_matches']==0]
    best=max(zero_wrong,key=lambda r:(r['correct_named_matches'],r['threshold'],r['margin']))
    result={'status':'exploratory_calibration','source_run':a.original_run.name,'trials':len(trials),
        'selected_zero_observed_wrong_development_point':best,
        'scope':['Selected on the same 31 named development labels: 15 originally enrolled and 16 not in the original gallery.',
                 'The 9 Unnamed observations have no identity ground truth and are not scored as strangers.',
                 'Zero observed wrong assignments on a small development set is not a false-match guarantee.',
                 'Applying this point to a larger gallery changes the operating conditions; no held-out accuracy claim.']}
    if a.expanded_run:
        expanded=json.loads((a.expanded_run/'private_predictions.json').read_text())
        candidates=[]
        for r in expanded:
            if (r['model'],r['variant'],r['gallery_scoring'])!=(best['model'],best['variant'],best['scoring']):continue
            old=r['prediction'];match=old['candidate'] is not None and old['score']>=best['threshold'] and old['margin']>=best['margin']
            candidates.append(dict(r,prediction=dict(old,name=old['candidate'] if match else None,reason='development_calibrated_proposal' if match else 'uncertain')))
        resolve_duplicates(candidates)
        evaluation=[r for r in candidates if r['role']=='evaluation']
        result['expanded_gallery_proposal']={'source_run':a.expanded_run.name,'later_frame_observations':len(evaluation),
            'automatic_named_candidates':sum(r['prediction']['name'] is not None for r in evaluation),
            'verified_correct_names':None,'scope':'No human identity labels on this later frame; candidate correctness is unverified.'}
        write_json(a.expanded_run/'private_calibrated_predictions.json',candidates)
    write_json(a.original_run/'calibration_trials.json',trials)
    write_json(ROOT/'documentation/SG02_Matching_Calibration.json',result)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()

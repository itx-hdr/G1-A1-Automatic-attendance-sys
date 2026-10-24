"""Export anonymous dataset checks and package the private calibrated proposal."""
from collections import Counter
import hashlib,json,subprocess,sys
from pathlib import Path
from video_evaluation import ROOT,write_json


def main():
    results=ROOT/'evaluation/results'
    expanded=json.loads((results/'matching_latest.json').read_text(encoding='utf-8'))
    summary=expanded['summary']
    summary['limits']=[x.replace('Named prediction counts alone are not correct matches. Partial labels do not establish30/40.',
        'Named prediction counts alone are not correct matches. Prioritize correct assignments and explicit Unknown; no fixed naming quota applies.') for x in summary['limits']]
    assert summary['gallery_mode']=='photos_plus_named_development_crops'
    reference=summary.get('original_dataset_reference')
    if reference is None:raise ValueError('Run original-gallery comparison with the same models/labels first')
    original=results/reference['run'];current=results/summary['run']
    subprocess.run([sys.executable,str(ROOT/'evaluation/calibrate_matching.py'),
        '--original-run',str(original),'--expanded-run',str(current)],check=True)
    calibration=json.loads((ROOT/'documentation/SG02_Matching_Calibration.json').read_text())
    expanded['calibration']=calibration
    expanded['calibrated_predictions']=json.loads((current/'private_calibrated_predictions.json').read_text())
    write_json(results/'matching_latest.json',expanded)
    write_json(results/'matching_summary_latest.json',summary)
    write_json(ROOT/'documentation/SG02_Matching_Comparison_Summary.json',summary)
    (results/'matching_data.js').write_text('window.SG02_MATCHING='+json.dumps(expanded,allow_nan=False)+';',encoding='utf-8')
    task=expanded['task'];truth=expanded['labels']
    gallery={''.join(c for c in row['name'].casefold() if c.isalnum()) for row in task['gallery']}
    named=[v for v in truth.values() if v['role']=='development' and v['status']=='named']
    known=sum(''.join(c for c in v['name'].casefold() if c.isalnum()) in gallery for v in named)
    model_checks=[]
    for model in summary['models']:
        settings=[r for r in reference['settings'] if r['model']==model['name']]
        photo=max(settings,key=lambda r:(r['original_photo_leave_one_image_out']['correct_names'],
                                      -r['original_photo_leave_one_image_out']['wrong_names']))
        video=max(settings,key=lambda r:(r['original_gallery_video_label_check']['correct_named_matches'],
                                      -r['original_gallery_video_label_check']['wrong_named_matches']))
        model_checks.append({'model':model['name'],'default_threshold':model['threshold'],'default_margin':model['margin'],
            'photo_leave_one_out':dict(photo['original_photo_leave_one_image_out'],variant=photo['variant'],scoring=photo['scoring']),
            'original_gallery_to_labeled_video':dict(video['original_gallery_video_label_check'],variant=video['variant'],scoring=video['scoring'])})
    report={'status':'completed_with_evaluation_limit','original_run':reference['run'],'expanded_run':summary['run'],
        'original_gallery':{'identities':20,'photos':60},
        'manual_development':{'observations':40,'named':len(named),'names_in_original_database':known,
                              'new_names_not_in_original_database':len(named)-known,'unnamed_display_labels':9},
        'expanded_gallery_identities':summary['gallery_identity_count'],'settings_per_gallery':summary['compared_settings'],
        'model_checks':model_checks,'calibration':calibration,
        'objective':{'fixed_naming_quota_retired':True,'priority':'Correct enrolled identities, few wrong assignments, and explicit Unknown for uncertainty; validate coverage on independent labels.'},
        'later_frame':{'observations':42,'manual_identity_labels':0,
                       'max_default_named_predictions':max(r['automatic_named_predictions'] for r in summary['settings']),
                       'verified_correct_names':None},
        'limits':['User cannot identify further evaluation faces; retain that limit rather than fabricate labels.',
            'Unnamed numbers are display aliases for observations, not identities linked across frames.',
            'Calibration uses the same 31 named development observations; no independent test accuracy claim.',
            'Photo leave-one-image-out holds out the image, not the person; gallery contains other views of the same 20 people.',
            'No fixed naming quota applies. Independent-session matching quality and real-time Jetson performance remain unmeasured.']}
    write_json(ROOT/'documentation/SG02_Dataset_Check.json',report)
    write_json(current/'dataset_check.json',report)
    print(json.dumps({'status':report['status'],'original_run':reference['run'],'expanded_run':summary['run'],
        'manual_named':len(named),'known_original':known,'new_names':len(named)-known,'settings_per_gallery':summary['compared_settings']}))


if __name__=='__main__':main()

"""Verify SG2 image-quality contracts against a downloaded team source ZIP.

Does not import or execute recognition, identity tracking, or attendance code.
The ZIP must come from the intended GitHub revision; --commit records the
revision observed by the operator, not an assertion extracted from the ZIP.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone, timedelta
import hashlib
import json
from pathlib import Path
import sys
import zipfile

import numpy as np
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'modules/sg2_face_quality'))
from sg2_face_quality.protocol import validate_input, validate_output
from sg2_face_quality.storage import load_artifact, load_original

SCHEMAS = {
    'SG1_output': 'modules/sg1_face_detection/sg1_face_detection/schemas/output.schema.json',
    'SG2_input': 'modules/sg2_face_quality/sg2_face_quality/schemas/input.schema.json',
    'SG2_output': 'modules/sg2_face_quality/sg2_face_quality/schemas/output.schema.json',
    'SG3_input': 'modules/sg3_face_recognition/sg3_recognition/schemas/input.schema.json',
    'SG3_output': 'modules/sg3_face_recognition/sg3_recognition/schemas/output.schema.json',
    'SG4_input': 'modules/sg4_tracking/schemas/input.schema.json',
    'SG4_output': 'modules/sg4_tracking/schemas/output.schema.json',
    'SG5_input': 'modules/sg5_attendance/sg5_attendance/schemas/sg4.input.schema.json',
}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(value):
    return hashlib.sha256(value).hexdigest()


def canonical(schema):
    return json.dumps(schema, sort_keys=True, separators=(',', ':')).encode()


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def check_pixels(message, runtime, expected_normalization):
    validate_output(message)
    if message['normalization'] != expected_normalization:
        raise ValueError('Output normalization disagrees with the shared baseline.')
    for face in message['faces']:
        if face['accepted']:
            rgb = load_artifact(face['aligned_face'], runtime)
            tensor = load_artifact(face['tensor'], runtime)
            if rgb.shape != (112, 112, 3) or rgb.dtype != np.uint8:
                raise ValueError('Unexpected aligned-image shape/type.')
            if tensor.shape != (3, 112, 112) or tensor.dtype != np.float32 or not tensor.flags.c_contiguous:
                raise ValueError('Unexpected normalized-pixel shape/type/layout.')
            expected = np.ascontiguousarray(((rgb.astype(np.float32) - 127.5) / 127.5).transpose(2, 0, 1))
            np.testing.assert_array_equal(tensor, expected)
        elif face['aligned_face'] is not None or face['tensor'] is not None:
            raise ValueError('Rejected observation unexpectedly has an accepted artifact.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--team-archive', type=Path, required=True)
    parser.add_argument('--run-dir', type=Path, required=True, help='Native desktop run directory containing Summary.json.')
    parser.add_argument('--commit', required=True, help='Full revision observed on GitHub for the downloaded main branch.')
    args = parser.parse_args()
    if len(args.commit) != 40 or any(c not in '0123456789abcdef' for c in args.commit):
        parser.error('--commit must be a full lowercase Git SHA.')
    output = args.run_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    checks = []

    def record(name, condition, scope):
        checks.append({'check': name, 'passed': bool(condition), 'scope': scope})

    with zipfile.ZipFile(args.team_archive) as archive:
        prefixes = {name.split('/')[0] for name in archive.namelist() if '/' in name}
        if len(prefixes) != 1:
            raise ValueError('Expected a single-root GitHub source archive.')
        prefix = prefixes.pop() + '/'
        schemas = {key: json.loads(archive.read(prefix + path)) for key, path in SCHEMAS.items()}
        for schema in schemas.values():
            Draft202012Validator.check_schema(schema)
        record('SG1 output = local SG2 input', schemas['SG1_output'] == read_json(ROOT / 'modules/sg2_face_quality/sg2_face_quality/schemas/input.schema.json'),
               'Current downloaded source schema equality; no SG1 process launched.')
        record('Local SG2 output = SG3 input', read_json(ROOT / 'modules/sg2_face_quality/sg2_face_quality/schemas/output.schema.json') == schemas['SG3_input'],
               'Current downloaded source schema equality; no recognition model executed.')
        record('SG3 output = SG4 input', schemas['SG3_output'] == schemas['SG4_input'], 'Static schema equality only.')
        record('SG4 output = SG5 input', schemas['SG4_output'] == schemas['SG5_input'], 'Static schema equality only.')
        for kind in ('input', 'output'):
            local = read_json(ROOT / f'modules/sg2_face_quality/sg2_face_quality/schemas/{kind}.schema.json')
            record(f'Packaged SG2 {kind} schema = archived SG2 contract', local == schemas['SG2_' + kind],
                   'Detect drift between reference SG2 schemas and executed validators.')
        baseline_config = json.loads(archive.read(prefix + 'modules/sg2_face_quality/configs/default.json'))
        record('Standard defaults = team main', baseline_config == read_json(ROOT / 'modules/sg2_face_quality/configs/default.json'),
               'Recovery is an explicitly separate profile; Standard defaults are compared here.')
        core = {}
        for name in ('quality.py', 'geometry.py', 'storage.py', 'protocol.py', 'config.py', 'landmarks.py', 'model.py', 'pipeline.py'):
            path = 'modules/sg2_face_quality/sg2_face_quality/' + name
            core[name] = digest(archive.read(prefix + path)) == digest((ROOT / path).read_bytes())
        record('Eight Standard core source files match main', all(core.values()), 'Byte-hash comparison, excluding the separate recovery and demo additions.')

    latest = read_json(output / 'Summary.json')
    runtime = Path(latest['runtime_root'])
    upstream = read_jsonl(runtime / 'sg01-inputs.jsonl')
    sg1_validator = Draft202012Validator(schemas['SG1_output'])
    sg3_validator = Draft202012Validator(schemas['SG3_input'])
    for source in upstream:
        sg1_validator.validate(source)
        validate_input(source)
        load_original(source['frame'], runtime / 'frames')
    record('Saved SG1-style inputs validate and source frames load', bool(upstream),
           'Actual replay inputs with supplied adapter boxes; not execution of the team SG1 detector.')
    normalization = {'size': 112, 'color_space': 'RGB', 'layout': 'CHW', 'dtype': 'float32',
                     'mean': [127.5] * 3, 'std': [127.5] * 3, 'formula': '(RGB_pixel-mean)/std'}
    counts = {}
    accepted_example = None
    for method in ('standard', 'recovery'):
        downstream = read_jsonl(runtime / f'{method}-sg02.jsonl')
        if len(downstream) != len(upstream):
            raise ValueError('Input/output frame count differs.')
        accepted = rejected = 0
        for source, result in zip(upstream, downstream):
            sg3_validator.validate(result)
            check_pixels(result, runtime / method, normalization)
            for key in ('schema_version', 'stream_id', 'frame_id', 'timestamp_ms'):
                if result[key] != source[key]:
                    raise ValueError(f'{method} changed {key}.')
            if result['source_frame'] != source['frame'] or len(result['faces']) != len(source['faces']):
                raise ValueError('Source provenance or observation count changed.')
            for index, (before, after) in enumerate(zip(source['faces'], result['faces'])):
                if after['face_index'] != index or before['bbox'] != after['bbox'] or before['confidence'] != after['detection_confidence']:
                    raise ValueError('Source face index/box/confidence changed.')
                accepted += int(after['accepted'])
                rejected += int(not after['accepted'])
                if after['accepted']:
                    accepted_example = (result, method)
        counts[method] = {'frames': len(downstream), 'accepted': accepted, 'rejected': rejected}
        record(f'{method}: downstream schema, pixels and metadata pass', True,
               'Validates images/normalized pixels and schema only; no embedding or identity inference.')
    if accepted_example is None:
        raise ValueError('No accepted artifact available to exercise negative controls.')
    for control in ('wrong_normalization', 'wrong_pixel_layout'):
        bad = copy.deepcopy(accepted_example[0])
        if control == 'wrong_normalization':
            bad['normalization']['mean'] = [0, 0, 0]
        else:
            next(face for face in bad['faces'] if face['accepted'])['tensor']['shape'] = [112, 112, 3]
        rejected_control = False
        try:
            check_pixels(bad, runtime / accepted_example[1], normalization)
        except (ValueError, AssertionError):
            rejected_control = True
        record(f'Negative control rejected: {control}', rejected_control, 'In-memory malformed copy; saved evidence is unchanged.')

    report = {
        'status': 'passed' if all(item['passed'] for item in checks) else 'failed',
        'date': datetime.now(timezone(timedelta(hours=5))).isoformat(), 'main_commit_observed': args.commit,
        'source_archive_sha256': digest(args.team_archive.read_bytes()), 'demo_run': latest['run'],
        'checks': checks, 'schema_sha256': {key: digest(canonical(value)) for key, value in schemas.items()},
        'core_source_matches': core, 'current_replay': counts,
        'scope': 'SG2 quality-only replay, actual image-format/metadata checks, and static neighboring contracts. '
                 'No student identification, SG3 model execution, SG4/SG5 process run, live team transport, or Jetson hardware test.',
        'remaining': ['Quality/pose calibration on independent camera data', 'Physical Jetson stack and camera verification',
                      'Team members must verify their actual runtime services and shared artifact lifetimes.'],
    }
    (output / 'Team_Compatibility.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    (output / 'Team_Compatibility.txt').write_text('\n'.join(('PASS' if c['passed'] else 'FAIL') + ': ' + c['check'] + ' | ' + c['scope'] for c in checks), encoding='utf-8')
    print(json.dumps({'status': report['status'], 'checks': len(checks), 'replay': counts, 'main': args.commit}, indent=2))
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())

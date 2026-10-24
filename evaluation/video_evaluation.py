"""Sample a real classroom video through SG02 without recognizing identities.

Private previews and face diagnostics stay in evaluation/results/. Summary JSON
contains aggregate measurements only. This tests QualityProcessor directly;
the existing photo/IPC suite separately tests file-backed V1 transport.
"""
import argparse
from collections import Counter
from dataclasses import asdict, replace
import csv
import hashlib
import json
from pathlib import Path
import platform
import sys
import time

import cv2
import numpy as np
from adapter import Detector
from sg2_face_quality.config import QualityConfig
from sg2_face_quality.geometry import roi_bounds
from sg2_face_quality.model import MODEL_SHA256, download_model
from sg2_face_quality.quality import QualityProcessor, basic_metrics, hard_reasons

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_VIDEO = ROOT.parent / 'CR28_busy_15min_29m06s_to_44m06s.mp4'


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def image_write(path, image):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), image):
        raise OSError(f'Cannot save {path}')


def stats(values):
    return {key: float(function(values)) if values else None for key, function in (
        ('mean', np.mean), ('median', np.median),
        ('p95', lambda data: np.percentile(data, 95)),
        ('min', np.min), ('max', np.max))}


def verify_pair(result, pair, image):
    if not result['accepted']:
        assert pair is None and result['rejection_reasons']
        return
    assert pair is not None and not result['rejection_reasons']
    rgb, tensor = pair
    assert rgb.dtype == np.uint8 and rgb.shape == (112, 112, 3)
    assert tensor.dtype == np.float32 and tensor.shape == (3, 112, 112)
    assert tensor.flags.c_contiguous and np.isfinite(tensor).all()
    assert tensor.min() >= -1 and tensor.max() <= 1
    expected = (rgb.astype(np.float32) - 127.5).transpose(2, 0, 1) / 127.5
    np.testing.assert_allclose(tensor, expected, atol=1e-7)
    matrix = np.asarray(result['alignment']['matrix'])
    warp = cv2.warpAffine(image, matrix, (112, 112), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    np.testing.assert_array_equal(rgb, cv2.cvtColor(warp, cv2.COLOR_BGR2RGB))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video', type=Path, default=DEFAULT_VIDEO)
    parser.add_argument('--samples', type=int, default=180)
    parser.add_argument('--detector-max-side', type=int, default=960)
    parser.add_argument('--start-sec', type=float, default=0)
    parser.add_argument('--end-sec', type=float)
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation/results')
    args = parser.parse_args()
    if args.samples < 2 or args.detector_max_side < 320:
        parser.error('Use at least 2 samples and a detector maximum side of at least 320.')
    video = args.video.resolve()
    if not video.is_file():
        parser.error(f'Video not found: {video}. Pass --video with its local path.')
    cv2.setNumThreads(2)
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise RuntimeError('Video could not be opened')
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width, height = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if fps <= 0 or frame_count < 2:
        cap.release()
        raise RuntimeError('Missing usable video frame count/FPS metadata')
    duration = frame_count / fps
    end = duration if args.end_sec is None else args.end_sec
    if not 0 <= args.start_sec < end <= duration:
        cap.release()
        parser.error('Requested start/end must be inside the video duration.')
    first_frame = int(np.ceil(args.start_sec * fps))
    last_frame = min(frame_count - 1, int(np.ceil(end * fps)) - 1)
    if last_frame <= first_frame:
        cap.release()
        parser.error('The selected time range must contain at least two frames.')
    requested_last_frame = last_frame
    end_probes = []
    # MP4 indexes can advertise trailing frames that cannot be decoded. Freeze
    # the sample schedule only after verifying its endpoint. Failures inside
    # that schedule still abort the run rather than silently dropping samples.
    for candidate in range(last_frame, max(first_frame, last_frame - int(np.ceil(2 * fps))) - 1, -1):
        cap.set(cv2.CAP_PROP_POS_FRAMES, candidate)
        probe_ok, _ = cap.read()
        probe_actual = int(round(cap.get(cv2.CAP_PROP_POS_FRAMES))) - 1
        end_probes.append({'requested_frame': candidate, 'decoded': bool(probe_ok), 'reported_frame': probe_actual})
        if probe_ok and probe_actual == candidate:
            last_frame = candidate
            break
    else:
        cap.release()
        raise RuntimeError('Could not establish a readable endpoint within the last two seconds')
    if last_frame <= first_frame:
        cap.release()
        parser.error('The verified readable range must contain at least two frames.')
    if last_frame != requested_last_frame:
        print(json.dumps({'container_last_requested_frame': requested_last_frame,
            'verified_last_decodable_frame': last_frame,
            'trailing_unreadable_index_entries': requested_last_frame - last_frame}), flush=True)
    indices = np.unique(np.linspace(first_frame, last_frame,
                                   min(args.samples, last_frame - first_frame + 1), dtype=int))
    selected = set(np.linspace(0, len(indices) - 1, min(12, len(indices)), dtype=int))
    result_root = args.output.resolve()
    result_root.mkdir(parents=True, exist_ok=True)
    run = result_root / ('video-' + time.strftime('%Y%m%d-%H%M%S'))
    run.mkdir(exist_ok=False)
    download_model()
    config = QualityConfig()
    standard = QualityProcessor(config)
    processors = {
        'standard': standard,
        'blur30': QualityProcessor(replace(config, min_blur_variance=30), landmarker=standard.landmarker),
    }
    detector = Detector(max_side=args.detector_max_side)
    labels = {'standard': 'Standard blur 80', 'blur30': 'Blur 30 parameter alternative',
              'basic': 'Basic gates and resize backup'}
    counters = {name: {'accepted': 0, 'reasons': Counter(), 'face_ms': [], 'frame_ms': [],
                       'tensors_verified': 0} for name in labels}
    detector_times, decoded_indices, widths, heights = [], [], [], []
    frame_rows, selected_frames, frame_counts = [], [], []
    started = time.perf_counter()
    try:
        with (run / 'private_face_diagnostics.jsonl').open('w', encoding='utf-8') as diagnostics:
            for ordinal, frame_index in enumerate(indices):
                cap.set(cv2.CAP_PROP_POS_FRAMES, int(frame_index))
                ok, image = cap.read()
                if not ok:
                    raise RuntimeError(f'Failed to decode requested frame {frame_index}; run is incomplete')
                actual = int(round(cap.get(cv2.CAP_PROP_POS_FRAMES))) - 1
                if actual != int(frame_index):
                    raise RuntimeError(f'Seek returned frame {actual}, expected {frame_index}')
                timestamp = actual / fps
                source_digest = hashlib.sha256(image.tobytes()).hexdigest()
                faces, detector_ms = detector.detect(image)
                detector_times.append(detector_ms)
                decoded_indices.append(actual)
                frame_counts.append(len(faces))
                widths.extend(face['bbox'][2] for face in faces)
                heights.extend(face['bbox'][3] for face in faces)
                private_frame = {'sample_index': ordinal, 'frame_id': actual,
                                 'timestamp_seconds': timestamp, 'faces': []}
                display = image.copy() if ordinal in selected else None
                standard_accepted = 0
                for profile, processor in processors.items():
                    per_frame_ms = 0.
                    for face_index, face in enumerate(faces):
                        tick = time.perf_counter()
                        result, pair, roi = processor.process_face(image, face, face_index)
                        elapsed = (time.perf_counter() - tick) * 1000
                        per_frame_ms += elapsed
                        counter = counters[profile]
                        counter['face_ms'].append(elapsed)
                        counter['accepted'] += int(result['accepted'])
                        counter['reasons'].update(result['rejection_reasons'])
                        verify_pair(result, pair, image)
                        counter['tensors_verified'] += int(result['accepted'])
                        diagnostics.write(json.dumps({'sample_index': ordinal, 'frame_id': actual,
                            'timestamp_seconds': timestamp, 'profile': profile,
                            'quality_function_result': result, 'process_face_ms': elapsed}, allow_nan=False) + '\n')
                        if profile == 'standard':
                            standard_accepted += int(result['accepted'])
                            if display is not None:
                                key = f'frame-{ordinal:03d}-face-{face_index:03d}'
                                roi_path = run / 'previews' / (key + '-roi.png')
                                image_write(roi_path, roi)
                                aligned_path = None
                                if pair is not None:
                                    aligned_path = run / 'previews' / (key + '-aligned.png')
                                    image_write(aligned_path, cv2.cvtColor(pair[0], cv2.COLOR_RGB2BGR))
                                    # Fixed uniformly selected frames, not chosen by outcome.
                                    tensor_path = run / 'examples' / (key + '-tensor.npy')
                                    tensor_path.parent.mkdir(parents=True, exist_ok=True)
                                    np.save(tensor_path, pair[1], allow_pickle=False)
                                record = dict(result, roi_image=roi_path.relative_to(result_root).as_posix(),
                                    aligned_image=aligned_path.relative_to(result_root).as_posix() if aligned_path else None)
                                private_frame['faces'].append(record)
                                x, y, w, h = [round(value) for value in face['bbox']]
                                color = (60, 205, 80) if result['accepted'] else (60, 65, 225)
                                cv2.rectangle(display, (x, y), (x + w, y + h), color, 2)
                                cv2.putText(display, str(face_index), (x, max(18, y - 4)),
                                            cv2.FONT_HERSHEY_SIMPLEX, .55, color, 2)
                    counters[profile]['frame_ms'].append(per_frame_ms)
                backup_ms = 0.
                for face in faces:
                    tick = time.perf_counter()
                    x, y, w, h = roi_bounds(face['bbox'], image.shape[1], image.shape[0])
                    roi = image[y:y+h, x:x+w]
                    reasons = hard_reasons(basic_metrics(roi, config.max_blur_side), face['bbox'], config)
                    if not reasons:
                        cv2.cvtColor(cv2.resize(roi, (112, 112)), cv2.COLOR_BGR2RGB)
                    elapsed = (time.perf_counter() - tick) * 1000
                    backup_ms += elapsed
                    counters['basic']['face_ms'].append(elapsed)
                    counters['basic']['accepted'] += int(not reasons)
                    counters['basic']['reasons'].update(reasons)
                counters['basic']['frame_ms'].append(backup_ms)
                assert hashlib.sha256(image.tobytes()).hexdigest() == source_digest, 'Input image was modified'
                if display is not None:
                    image_path = run / 'previews' / f'frame-{ordinal:03d}.jpg'
                    scale = min(1., 1600 / display.shape[1])
                    image_write(image_path, cv2.resize(display, (round(width * scale), round(height * scale)), interpolation=cv2.INTER_AREA))
                    private_frame['image'] = image_path.relative_to(result_root).as_posix()
                    selected_frames.append(private_frame)
                frame_rows.append({'sample_index': ordinal, 'requested_frame': int(frame_index), 'decoded_frame': actual,
                    'timestamp_seconds': timestamp, 'faces': len(faces), 'standard_accepted': standard_accepted,
                    'source_pixels_sha256': source_digest})
                if ordinal % 10 == 0 or ordinal + 1 == len(indices):
                    print(json.dumps({'processed_samples': ordinal + 1, 'planned_samples': len(indices),
                        'face_observations': sum(frame_counts), 'standard_accepted': counters['standard']['accepted'],
                        'elapsed_seconds': round(time.perf_counter() - started, 1)}), flush=True)
    except Exception as error:
        write_json(run / 'failure.json', {'status': 'failed', 'completed_samples': len(frame_rows),
            'planned_samples': len(indices), 'error_type': type(error).__name__, 'error': str(error),
            'scope': 'Incomplete attempt. Do not present its partial counts as a completed evaluation.'})
        raise
    finally:
        cap.release()
    count = sum(frame_counts)
    profiles = []
    for name, counter in counters.items():
        assert len(counter['face_ms']) == count and len(counter['frame_ms']) == len(indices)
        profiles.append({'key': name, 'name': labels[name], 'face_observations': count,
            'accepted_or_basic_passed': counter['accepted'], 'rejected': count - counter['accepted'],
            'reason_counts_overlapping': dict(counter['reasons']), 'process_face_ms': stats(counter['face_ms']),
            'summed_quality_function_ms_per_sample': stats(counter['frame_ms']),
            'tensors_verified': counter['tensors_verified'],
            'limitation': 'No pose/landmarks/alignment or tensor output; not equivalent to full SG02.' if name == 'basic' else 'Configured quality decisions, not independently labeled accuracy.'})
    source_hash = sha256_file(video)
    summary = {'status': 'completed', 'date': time.strftime('%Y-%m-%d'), 'run': run.name,
        'source': {'file': video.name, 'sha256': source_hash, 'bytes': video.stat().st_size,
            'width': width, 'height': height, 'nominal_fps': fps, 'container_frames': frame_count,
            'duration_seconds': duration},
        'sampling': {'strategy': 'Uniform requested frame indices including both selected range endpoints',
            'requested_samples': args.samples, 'processed_samples': len(indices),
            'first_frame': decoded_indices[0], 'last_frame': decoded_indices[-1],
            'requested_end_index_before_decode_probe': requested_last_frame,
            'trailing_unreadable_index_entries': requested_last_frame - last_frame,
            'nominal_spacing_seconds': (decoded_indices[-1] - decoded_indices[0]) / fps / (len(indices) - 1),
            'every_requested_seek_verified': True, 'every_decoded_input_unchanged': True,
            'no_detection_samples': sum(value == 0 for value in frame_counts)},
        'detector_adapter': {'name': 'Pinned YuNet demonstration adapter, not team SG01',
            'max_side': args.detector_max_side, 'threshold': .7, 'nms_threshold': .3,
            'forward_ms_per_sample': stats(detector_times)},
        'counts': {'sampled_frames': len(indices), 'face_observations': count,
            'standard_accepted': counters['standard']['accepted'],
            'standard_rejected': count - counters['standard']['accepted'],
            'standard_tensors_verified': counters['standard']['tensors_verified'],
            'faces_per_sample': stats(frame_counts)},
        'original_detected_box_pixels': {'width': stats(widths), 'height': stats(heights)},
        'profiles': profiles, 'standard_config': asdict(config),
        'environment': {'platform': platform.platform(), 'python': sys.version,
            'opencv': cv2.__version__, 'numpy': np.__version__, 'opencv_threads': 2,
            'device': 'Windows CPU', 'model_sha256': MODEL_SHA256},
        'wall_seconds_including_both_profiles_backup_decode_checks_and_previews': time.perf_counter() - started,
        'scope': [
            'Real user-supplied classroom footage; sampled frames, not full-frame or continuous playback evaluation.',
            'Repeated face observations of the same classroom; no unique-person count or independent test-session claim.',
            'No manual detection, usability, pose or identity ground truth; no accuracy, FAR/FRR or recognition improvement claim.',
            'Fixed inherited Standard and preexisting blur30/basic comparisons; no thresholds tuned on the video.',
            'Every accepted Standard/blur30 RGB tensor checked against normalization and original-frame affine warp.',
            'QualityProcessor measured directly; V1 artifact/transport behavior is covered by the separate existing IPC check.',
            'Quality timings exclude decoding, adapter detection, file I/O and correctness checks; they are not end-to-end FPS.',
            'Sequential single-run timings have no repeated-trial uncertainty; no Jetson/GPU or attendance result.',
            'Frame previews, individual diagnostics and selected tensors remain in ignored local results.'
        ]}
    write_json(run / 'summary.json', summary)
    write_json(run / 'source_manifest.json', {'video_path': str(video), 'sha256': source_hash,
        'endpoint_decode_probes': end_probes, 'samples': frame_rows})
    with (run / 'frame_metrics.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(frame_rows[0]))
        writer.writeheader();writer.writerows(frame_rows)
    write_json(result_root / 'video_summary_latest.json', summary)
    payload = {'summary': summary, 'selected_frames': selected_frames}
    write_json(result_root / 'video_latest.json', payload)
    (result_root / 'video_data.js').write_text('window.SG02_VIDEO=' + json.dumps(payload, allow_nan=False) + ';', encoding='utf-8')
    print(json.dumps({'status': 'completed', 'run': run.name, 'counts': summary['counts'],
        'standard_reasons': profiles[0]['reason_counts_overlapping']}, indent=2), flush=True)


if __name__ == '__main__':
    main()

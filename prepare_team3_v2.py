"""CS 430 Team 3: verified selective extraction and source-data preparation.
Run: python prepare_team3.py --root .
Requires NumPy. Only load pickle-enabled NPY from the checksum-verified archives.
Does not create a database, compute final validity flags, or modify the allocation.
"""
import argparse
import csv
import hashlib
import gzip
import json
import os
import shutil
import tarfile
import time
from contextlib import contextmanager
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

import numpy as np

REV = '7f25e59b111ef3405aea242199ec3e07f2965c13'
VERSION = 'bodex_hf_7f25e59b'
ALLOCATION_SHA256 = 'a4d34edc739f60a208d8b65ef6f8686d11cbb8e607e00d3245a2edacb06d4ab8'
BASE_URL = f'https://huggingface.co/datasets/JiayiChenPKU/BODex/resolve/{REV}/'
ARCHIVES = {
    'allegro.tar.gz': (317751795, 'c77ecd237864d1d4dd5729398d2f8589c08b43f98ce8bf8fa37977fdcdb49be7', 'synthesized_grasps/'),
    'leap.tar.gz': (321743554, '2cec61995e612cdff83ca927908983bcce02ad301d8a64afbac0fa40824cc28a', 'synthesized_grasps/'),
    'shadow.tar.gz': (365626606, 'd92b17d73bf68f8b0d1dd8f879a07e37414ea337125a22d7d29258935384dc87', 'synthesized_grasps/'),
    'DGN_2k_processed.tar.gz': (547813178, '4104b81bc5c01b458ad66be37b45f8e0a6d79c07258908cdc2a438c0119132ec', 'object_assets/'),
}
ASSETS = 'DGN_2k_processed.tar.gz'
HANDS = {'allegro': 16, 'leap': 16, 'shadow': 22}
VARIANTS = ('scale006', 'scale008', 'scale010', 'scale012')
STAGES = ('pregrasp_qpos', 'grasp_qpos', 'squeeze_qpos')
BLOCK = 1024 * 1024


def sha256_file(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(BLOCK), b''):
            h.update(block)
    return h.hexdigest()


def write_csv(path, fields, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def member_name(name):
    # Canonical POSIX path; allow archive's conventional leading './' only.
    while name.startswith('./'):
        name = name[2:]
    p = PurePosixPath(name)
    if p.is_absolute() or '..' in p.parts or '\\' in name:
        raise ValueError(f'Unsafe archive path: {name}')
    return p.as_posix()


def allocation(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    selected = {a: {} for a in ARCHIVES}
    objects, scales, combinations = {}, {}, defaultdict(set)
    for r in rows:
        if (r['team'], r['dataset'], r['unit_type'], r['split_origin']) != ('3', 'bodex', 'object_hand_scale_file', 'primary_object_split_v1'):
            raise ValueError(f'Wrong allocation row: {r}')
        code = r['source_object_id']
        if r['split'] not in ('train', 'val', 'test') or r['source_official_split'] not in ('train', 'test'):
            raise ValueError(f'Invalid split: {r}')
        arc, inner = r['source_file'].split('::', 1)
        hand = arc.removesuffix('.tar.gz')
        variant = PurePosixPath(inner).stem
        if hand not in HANDS or variant not in VARIANTS or inner != f'bodex_{hand}/succ_collect/{code}/floating/{variant}.npy':
            raise ValueError(f'Unexpected grasp path: {r["source_file"]}')
        if inner in selected[arc]:
            raise ValueError(f'Duplicate allocated file: {inner}')
        mesh_arc, mesh = r['mesh_reference'].split('::', 1)
        if mesh_arc != ASSETS or mesh != f'DGN_2k/processed_data/{code}/mesh/simplified.obj':
            raise ValueError(f'Unexpected mesh reference: {r["mesh_reference"]}')
        info = dict(source_object_id=code, category=r['category'], split=r['split'],
                    split_origin=r['split_origin'], source_official_split=r['source_official_split'], mesh_relpath=mesh)
        if code in objects and objects[code] != info:
            raise ValueError(f'Conflicting object metadata: {code}')
        objects[code] = info
        scene = f'DGN_2k/scene_cfg/{code}/floating/{variant}.npy'
        meta = dict(source_object_id=code, variant=variant, hand=hand, expected_grasps=int(r['est_grasps']),
                    expected_bytes=r['est_bytes'], scale_cfg_relpath=scene)
        selected[arc][inner] = ('grasp_npy', meta)
        selected[ASSETS][mesh] = ('mesh', {'source_object_id': code})
        scale_meta = dict(source_object_id=code, variant=variant, allocated_scale=r['scale'])
        if scene in scales and scales[scene] != scale_meta:
            raise ValueError(f'Conflicting scale metadata: {scene}')
        scales[scene] = scale_meta
        selected[ASSETS][scene] = ('scale_npy', scale_meta)
        combinations[code].add((hand, variant))
    expected = {(h,v) for h in HANDS for v in VARIANTS}
    if any(v != expected for v in combinations.values()):
        raise ValueError('At least one object lacks all 12 assigned hand/scale combinations.')
    for split in ('train', 'test'):
        selected[ASSETS][f'DGN_2k/valid_split/{split}.json'] = ('official_split', {'split': split})
    if len(rows) != 9552 or len(objects) != 796 or len(scales) != 3184:
        raise ValueError(f'Unexpected Team 3 allocation: {len(rows)} rows, {len(objects)} objects, {len(scales)} scale files.')
    return rows, selected, objects


@contextmanager
def open_tar_with_progress(path, label, total_selected):
    """Stream via gzip's bounded decompressor; report compressed-byte progress."""
    size = path.stat().st_size
    started = last = time.monotonic()
    with path.open('rb') as raw:
        with gzip.GzipFile(fileobj=raw, mode='rb') as gz:
            with tarfile.open(fileobj=gz, mode='r|', bufsize=128 * 1024) as tar:
                def progress(scanned, matched, force=False):
                    nonlocal last
                    now = time.monotonic()
                    if force or now - last >= 2:
                        read = raw.tell()
                        percent = min(100.0, 100.0 * read / max(size, 1))
                        print(f'  {label}: {percent:5.1f}% compressed bytes read | '
                              f'{scanned:,} entries scanned | {matched:,}/{total_selected:,} selected | '
                              f'{now-started:.1f}s elapsed', flush=True)
                        last = now
                yield tar, progress


def inspect_archive(path, wanted):
    """Dry-run: read headers only, record exact selected file sizes; do not extract."""
    found = {}
    scanned = 0
    with open_tar_with_progress(path, 'Listing', len(wanted)) as (tar, progress):
        for scanned, m in enumerate(tar, 1):
            progress(scanned, len(found))
            name = member_name(m.name)
            if name not in wanted:
                continue
            if not m.isfile() or name in found:
                raise ValueError(f'Non-regular or duplicate selected member: {path.name}::{name}')
            found[name] = m.size
        progress(scanned, len(found), force=True)
    missing = set(wanted) - set(found)
    if missing:
        raise ValueError(f'{path.name}: {len(missing)} missing paths; examples: {sorted(missing)[:5]}')
    return found


def extract_selected(path, wanted, found, data_dir):
    """Second sequential pass; extract only exact whitelisted regular files."""
    seen = set()
    scanned = 0
    with open_tar_with_progress(path, 'Extracting', len(wanted)) as (tar, progress):
        for scanned, m in enumerate(tar, 1):
            progress(scanned, len(seen))
            name = member_name(m.name)
            if name not in wanted:
                continue
            if name in seen or not m.isfile() or m.size != found[name]:
                raise ValueError(f'Archive changed or duplicated member: {name}')
            seen.add(name)
            target = data_dir.joinpath(*PurePosixPath(name).parts)
            # Also prevent traversal through an existing symlink in the local tree.
            if not target.resolve().is_relative_to(data_dir.resolve()):
                raise ValueError(f'Unsafe extraction target: {target}')
            target.parent.mkdir(parents=True, exist_ok=True)
            temp = target.with_name(target.name + '.part')
            if temp.is_symlink():
                raise ValueError(f'Unsafe temporary file: {temp}')
            h = hashlib.sha256()
            count = 0
            with tar.extractfile(m) as src, temp.open('wb') as dst:
                for chunk in iter(lambda: src.read(BLOCK), b''):
                    h.update(chunk)
                    dst.write(chunk)
                    count += len(chunk)
            if count != m.size:
                raise IOError(f'Incomplete extraction: {name}')
            os.replace(temp, target)
            yield name, target, count, h.hexdigest()
        progress(scanned, len(seen), force=True)
    if seen != set(wanted):
        raise ValueError(f'Incomplete extraction: {path.name}')


def inspect_grasp(path, meta):
    d = np.load(path, allow_pickle=True).item()
    if not isinstance(d, dict) or not set(STAGES + ('scene_path',)).issubset(d):
        raise ValueError('Required grasp dictionary keys missing')
    a = [np.asarray(d[k]) for k in STAGES]
    n_joint = HANDS[meta['hand']]
    if any(v.ndim != 2 or v.shape[1] != 7 + n_joint or v.dtype != np.float32 for v in a) or len({v.shape for v in a}) != 1:
        raise ValueError(f'Invalid stage shape or dtype: {[(v.shape, str(v.dtype)) for v in a]}')
    n = len(a[0])
    # Preliminary source-level diagnostics, not the final SQL validity flags.
    p, g, s = [v.astype(np.float64) for v in a]
    finite = np.logical_and.reduce([np.isfinite(v).all(axis=1) for v in (p,g,s)])
    unit = np.logical_and.reduce([np.abs(np.linalg.norm(v[:,3:7], axis=1)-1) <= 1e-4 for v in (p,g,s)])
    squeeze = (s[:,:7] == g[:,:7]).all(axis=1) & (np.abs(s[:,7:] - (2*g[:,7:] - p[:,7:])) <= 1e-6).all(axis=1)
    scene = d['scene_path']
    expected_scene = 'assets/object/' + meta['scale_cfg_relpath']
    return dict(actual_grasps=n, configurations=3*n, width=7+n_joint,
                dtype='float32', scene_path=str(scene), scene_path_matches=bool(scene == expected_scene),
                nonfinite_grasps=int((~finite).sum()), quaternion_failures=int((~unit).sum()),
                squeeze_failures=int((~squeeze).sum()), count_matches=(n == meta['expected_grasps']))


def inspect_scale(path, meta):
    d = np.load(path, allow_pickle=True).item()
    code = meta['source_object_id']
    try:
        raw = d['scene'][code]['scale']
    except (KeyError, TypeError) as e:
        keys = list(d) if isinstance(d, dict) else type(d).__name__
        scene_keys = list(d['scene']) if isinstance(d, dict) and isinstance(d.get('scene'),dict) else None
        raise ValueError(f'Expected scene.{code}.scale; top-level keys={keys}; scene keys={scene_keys}') from e
    scale = np.asarray(raw, dtype=np.float64)
    if scale.shape != (3,) or not np.isfinite(scale).all():
        raise ValueError(f'Unexpected scale array: {raw!r}')
    return dict(scale_value=float(scale[0]), scale_json=json.dumps(scale.tolist(), allow_nan=False),
                source_field=f'scene.{code}.scale')


def split_codes(path):
    d = json.loads(path.read_text(encoding='utf-8'))
    # The documented split is a collection of object codes. Do not infer labels
    # from unknown structures: report the problem so the source can be inspected.
    if not isinstance(d, list) or not all(isinstance(x, str) for x in d):
        raise ValueError(f'Unexpected official split JSON structure in {path.name}: {type(d).__name__}')
    if len(d) != len(set(d)):
        raise ValueError(f'Duplicate codes in {path.name}')
    return set(d)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--allocation', type=Path, default=Path('team_3.csv'), help='Relative to root unless absolute')
    args = parser.parse_args()
    root = args.root.resolve()
    data_dir, prep = root/'data', root/'prep'
    prep.mkdir(parents=True, exist_ok=True)
    # Do not leave a previous PASS report visible during a rerun.
    (prep/'preparation_summary.json').unlink(missing_ok=True)
    if sha256_file(root/args.allocation) != ALLOCATION_SHA256:
        raise ValueError('team_3.csv differs from the original instructor release. Extract a fresh copy from the allocation ZIP; do not resave in Excel.')
    rows, selected, objects = allocation(root/args.allocation)
    print(f'Allocation: {len(objects):,} objects, {len(rows):,} grasp files; expected {sum(int(r["est_grasps"]) for r in rows):,} grasps.')
    inv, dry, audits, scales, errors = [], [], [], [], []
    inv_fields = ['source_name','source_version','source_url','archive_name','source_file_relpath','asset_kind','bytes','sha256','access_status']
    def inventory(arc, rel, kind, size, sha):
        return dict(source_name='bodex',source_version=VERSION,source_url=BASE_URL+ARCHIVES[arc][2]+arc,
                    archive_name=arc,source_file_relpath=rel,asset_kind=kind,bytes=size,sha256=sha,access_status='available')
    # Verify ALL archives before any extraction or pickle loading.
    for arc,(expected_size,expected_hash,_) in ARCHIVES.items():
        path = root/arc
        print(f'Verifying {arc} ...', flush=True)
        size = path.stat().st_size
        sha = sha256_file(path)
        if size != expected_size or sha != expected_hash:
            raise ValueError(f'Checksum/size mismatch: {arc}\nActual: {size} bytes, {sha}\nExpected: {expected_size} bytes, {expected_hash}')
        inv.append(inventory(arc,arc,'archive',size,sha))
        print('  SHA-256 and size match.', flush=True)
    write_csv(prep/'SOURCE_INVENTORY.csv', inv_fields, inv)
    # Required dry run of all four archives before extracting any member.
    plans = {}
    for arc,wanted in selected.items():
        print(f'Dry-run listing {arc} ...', flush=True)
        plans[arc] = inspect_archive(root/arc,wanted)
        for name,size in plans[arc].items():
            dry.append(dict(archive_name=arc,source_file_relpath=name,kind=wanted[name][0],bytes=size))
        print(f'  All {len(wanted):,} required files found.', flush=True)
    write_csv(prep/'selected_files.csv', ['archive_name','source_file_relpath','kind','bytes'], dry)
    need = sum(x['bytes'] for x in dry)
    if shutil.disk_usage(root).free < need:
        raise OSError(f'Insufficient free space for selected files: need {need:,} bytes (conservative, includes existing files).')
    for arc,wanted in selected.items():
        print(f'Extracting and inspecting {arc} ...', flush=True)
        for name,path,size,sha in extract_selected(root/arc,wanted,plans[arc],data_dir):
            kind,meta = wanted[name]
            inv.append(inventory(arc,name,{'grasp_npy':'npy','scale_npy':'npy','official_split':'config','mesh':'mesh'}[kind],size,sha))
            try:
                if kind == 'grasp_npy':
                    rec = dict(source_file_relpath=name,sha256=sha,bytes=size,**meta,**inspect_grasp(path,meta))
                    audits.append(rec)
                    if not rec['count_matches']:
                        errors.append(dict(source_file_relpath=name,reason=f'Expected {meta["expected_grasps"]} grasps, actual {rec["actual_grasps"]}'))
                    if meta['expected_bytes'] and size != int(meta['expected_bytes']):
                        errors.append(dict(source_file_relpath=name,reason=f'Allocation byte count {meta["expected_bytes"]} differs from actual {size}'))
                elif kind == 'scale_npy':
                    scales.append(dict(source_file_relpath=name,sha256=sha,**meta,**inspect_scale(path,meta)))
            except Exception as e:
                errors.append(dict(source_file_relpath=name,reason=f'{type(e).__name__}: {e}'))
        # Save inventory incrementally at each archive boundary.
        write_csv(prep/'SOURCE_INVENTORY.csv',inv_fields,inv)
    try:
        train = split_codes(data_dir/'DGN_2k/valid_split/train.json')
        test = split_codes(data_dir/'DGN_2k/valid_split/test.json')
        if train & test or len(train) != 1918 or len(test) != 479:
            raise ValueError(f'Unexpected official splits: train={len(train)}, test={len(test)}, overlap={len(train & test)}')
        for code,info in objects.items():
            observed = 'train' if code in train else 'test' if code in test else None
            if observed != info['source_official_split']:
                errors.append(dict(source_file_relpath='DGN_2k/valid_split/',reason=f'{code}: allocation {info["source_official_split"]}, source {observed}'))
    except Exception as e:
        errors.append(dict(source_file_relpath='DGN_2k/valid_split/',reason=f'{type(e).__name__}: {e}'))
    write_csv(prep/'objects.csv', ['source_object_id','category','split','split_origin','source_official_split','mesh_relpath'], objects.values())
    audit_fields = ['source_file_relpath','sha256','bytes','source_object_id','variant','hand','expected_grasps','expected_bytes','scale_cfg_relpath','actual_grasps','configurations','width','dtype','scene_path','scene_path_matches','nonfinite_grasps','quaternion_failures','squeeze_failures','count_matches']
    write_csv(prep/'grasp_file_audit.csv',audit_fields,audits)
    write_csv(prep/'object_scales.csv',['source_file_relpath','sha256','source_object_id','variant','allocated_scale','scale_value','scale_json','source_field'],scales)
    write_csv(prep/'preparation_errors.csv',['source_file_relpath','reason'],errors)
    hand_counts = {h:sum(a['actual_grasps'] for a in audits if a['hand']==h) for h in HANDS}
    summary = dict(status='PASS' if not errors and len(audits)==len(rows) and len(scales)==3184 else 'REVIEW_REQUIRED',
                   allocation_sha256=sha256_file(root/args.allocation), source_version=VERSION, verified_archives=4,
                   allocated_objects=len(objects), assigned_grasp_files=len(rows), inspected_grasp_files=len(audits),
                   expected_grasps=sum(int(r['est_grasps']) for r in rows),actual_grasps=sum(hand_counts.values()),
                   grasps_by_hand=hand_counts, configurations=sum(a['configurations'] for a in audits),
                   inspected_scale_files=len(scales), meshes=sum(i['asset_kind']=='mesh' for i in inv),
                   object_splits=dict(Counter(o['split'] for o in objects.values())),
                   official_splits=dict(Counter(o['source_official_split'] for o in objects.values())),
                   preliminary_nonfinite_grasps=sum(a['nonfinite_grasps'] for a in audits),
                   preliminary_quaternion_failures=sum(a['quaternion_failures'] for a in audits),
                   preliminary_squeeze_failures=sum(a['squeeze_failures'] for a in audits),
                   preliminary_scene_path_failures=sum(a['actual_grasps'] for a in audits if not a['scene_path_matches']),
                   joint_limit_validation='deferred_to_importer', source_inventory_rows=len(inv), errors=len(errors))
    (prep/'preparation_summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))
    if summary['status'] != 'PASS':
        raise SystemExit('Preparation requires review: see prep/preparation_errors.csv. Do not import yet.')
    print('Preparation complete. Raw files are in data/; reports are in prep/.')


if __name__ == '__main__':
    main()

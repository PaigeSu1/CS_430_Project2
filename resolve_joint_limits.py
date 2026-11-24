"""Resolve the exact MJCF joint limits at the course-pinned revision.
Requires internet, Python 3.10+, no third-party packages. Does not modify MySQL.
Run from the package directory: python resolve_joint_limits.py
"""
import csv, hashlib, json, math, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'schema'
PIN = 'd9ea6cf'
REPO = 'JYChen18/DexGraspBench'
ORDERS = {
    'allegro': [f'{f}j{i}' for f in ('ff','mf','rf','th') for i in range(4)],
    'shadow': [f'rh_{f}FJ{i}' for f in ('F','M','R') for i in (4,3,2,1)] + ['rh_LFJ5','rh_LFJ4','rh_LFJ3','rh_LFJ2','rh_LFJ1'] + [f'rh_THJ{i}' for i in (5,4,3,2,1)],
    'leap': [f'{f}_{j}' for f in ('if','mf','rf') for j in ('mcp','rot','pip','dip')] + ['th_cmc','th_axl','th_mcp','th_ipl'],
}

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent':'CS430-Team3','Accept':'application/vnd.github+json' if 'api.github.com' in url else '*/*'})
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read()

def api(path):
    return json.loads(get('https://api.github.com/repos/'+path))

def ranges(xml, names):
    root = ET.fromstring(xml)
    compiler = root.find('compiler')
    angle = compiler.get('angle','degree') if compiler is not None else 'degree'
    if angle not in ('degree','radian'):
        raise ValueError(f'Unsupported angle convention: {angle}')
    if root.findall('.//include'):
        raise ValueError('Nested include needs manual resolution; refusing to guess ranges')
    classes = {'main': {}}
    def defaults(el, inherited):
        attrs = dict(inherited)
        j = el.find('joint')
        if j is not None:
            attrs.update(j.attrib)
        name = el.get('class','main')
        classes[name] = attrs
        for child in el.findall('default'):
            defaults(child, attrs)
    for default in root.findall('default'):
        defaults(default,{})
    result = {}
    def walk(el, active='main'):
        active = el.get('childclass',active)
        for child in el:
            if child.tag == 'joint' and child.get('name') in names:
                name = child.get('name')
                klass = child.get('class',active)
                attrs = {**classes[klass], **child.attrib}
                if attrs.get('limited') == 'false' or 'range' not in attrs:
                    raise ValueError(f'Unbounded or unspecified range: {name}')
                lo,hi = map(float,attrs['range'].split())
                if angle == 'degree' and attrs.get('type','hinge') == 'hinge':
                    lo,hi = math.radians(lo), math.radians(hi)
                if not (math.isfinite(lo) and math.isfinite(hi) and lo <= hi) or name in result:
                    raise ValueError(f'Bad/duplicate range: {name}')
                result[name]=(lo,hi)
            elif child.tag in ('body','worldbody'):
                walk(child,active)
    world = root.find('worldbody')
    if world is None: raise ValueError('Missing worldbody')
    walk(world)
    if set(result) != set(names): raise ValueError(f'Missing joint names: {set(names)-set(result)}')
    return result

def sql(s): return "'"+s.replace("'","''")+"'"

def main():
    revision = api(f'{REPO}/commits/{PIN}')['sha']
    sub = api(f'{REPO}/contents/third_party/mujoco_menagerie?ref={revision}')
    menagerie = sub['sha']
    if len(menagerie)!=40: raise ValueError('Unexpected submodule commit')
    print('DexGraspBench:',revision,'\nMenagerie:',menagerie)
    rows=[]; statements=['-- Verified against exact model XML files.','USE cs430_team3;','START TRANSACTION;']
    for hand,names in ORDERS.items():
        wrapper = f'https://raw.githubusercontent.com/{REPO}/{revision}/assets/hand/{hand}/right_hand.xml'
        url=wrapper
        if hand=='leap':
            # The wrapper at the pinned commit includes this Menagerie file.
            includes = ET.fromstring(get(wrapper)).findall('include')
            if not any(e.get('file','').endswith('mujoco_menagerie/leap_hand/right_hand.xml') for e in includes):
                raise ValueError('Unexpected LEAP include path')
            url=f'https://raw.githubusercontent.com/google-deepmind/mujoco_menagerie/{menagerie}/leap_hand/right_hand.xml'
        raw=get(url); limits=ranges(raw,names); digest=hashlib.sha256(raw).hexdigest()
        for i,name in enumerate(names):
            lo,hi=limits[name]; gid=f'bodex_{hand}_right'
            rows.append([gid,i,name,lo,hi,url,digest])
            note=f'Evaluation verified from {url}; XML SHA-256 {digest}. Synthesis release provenance remains separate/unconfirmed.'
            statements.append(f'UPDATE hand_joints SET mjcf_lower_rad={lo!r}, mjcf_upper_rad={hi!r}, reference_note={sql(note)} WHERE gripper_id={sql(gid)} AND joint_index={i} AND joint_name={sql(name)};')
        statements.append(f'UPDATE hand_models SET mjcf_commit={sql(revision)}, reference_note={sql("Evaluation verified: "+url+". Synthesis release revision not confirmed.")} WHERE gripper_id={sql("bodex_"+hand+"_right")};')
    assert len(rows)==54
    statements += ['COMMIT;','SELECT gripper_id, COUNT(*) AS joints, SUM(mjcf_lower_rad IS NULL OR mjcf_upper_rad IS NULL) AS missing_limits FROM hand_joints GROUP BY gripper_id;']
    with (DEST/'verified_evaluation_limits.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['gripper_id','joint_index','joint_name','mjcf_lower_rad','mjcf_upper_rad','source_url','xml_sha256']);w.writerows(rows)
    (DEST/'verified_evaluation_limits.sql').write_text('\n'.join(statements)+'\n',encoding='utf-8')
    print('Generated verified_evaluation_limits.sql and .csv (54 rows). Apply SQL after seed_reference_data.sql.')
if __name__=='__main__': main()

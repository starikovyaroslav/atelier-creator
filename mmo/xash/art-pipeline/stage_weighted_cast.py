#!/usr/bin/env python3
"""Stage verified derived Studio cast into an isolated native candidate.
No upload/publication. Defaults to seven roles; an explicit subset preserves verified unaffected models.
"""
import argparse, hashlib, json, pathlib, shutil, statistics

def read(path): return json.loads(path.read_text())
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path, body): path.write_text(json.dumps(body, ensure_ascii=False, indent=2)+'\n')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('candidate',type=pathlib.Path); p.add_argument('cast_build',type=pathlib.Path)
    p.add_argument('--roles',nargs='+',help='Explicit verified subset; preserve all other roles')
    opts=p.parse_args(); root=opts.candidate
    cast=root/'xash/shift/cast'; manifest=cast/'manifest.json'
    roster=read(manifest); proof=[]
    assert len(roster)==8 and len({r['style'] for r in roster})==8
    available={r['style'] for r in roster if r['style']!='default'}
    roles=set(opts.roles) if opts.roles else available
    assert roles and roles<=available and (not opts.roles or len(roles)==len(opts.roles))
    for existing in roster:
        path=cast/existing['file']
        assert path.is_file() and path.stat().st_size==existing['bytes'] and sha(path)==existing['sha'], f'Unverified existing role {existing["style"]}'
    for i,old in enumerate(roster):
        role=old['style']
        if role not in roles: continue
        source=opts.cast_build/role
        compiled=read(source/'compile-report.json')
        clean=read(source/'clean-report.json')
        turn=read(source/'turn-proof.json')
        parts=read(source/'parts-report.json')
        rig=read(source/'report.json')
        mdl=source/'worker-weighted.mdl'
        assert rig['style']==role and all(x['status']=='pass' for x in (rig,compiled,clean,turn))
        digest=sha(mdl)
        assert digest==compiled['mdlSha256'] and mdl.stat().st_size==compiled['bytes']
        walk=next(c for c in clean['clips'] if c['source']=='Walk_Loop')
        samples=walk['samples']; contact=[]
        # Planted toes within 4 cm of their lowest height, advancing backwards
        # in local frame. Extrapolate median contact displacement over a cycle.
        for k in ('toe1-1.L','toe1-1.R'):
            height=min(a[k][2] for a in samples)
            contact.extend((b[k][1]-a[k][1])*walk['fps'] for a,b in zip(samples,samples[1:])
                           if max(a[k][2],b[k][2])<height+.04 and b[k][1]>a[k][1])
        assert len(contact)>=10
        stride=round(statistics.median(contact)*walk['duration'],3)
        assert .5<=stride<=2.4
        assert compiled['bones']==53 and len(compiled['sequences'])==17 and len(turn['heading'])==43
        filename='a_'+digest[:20]+'.mdl'; shutil.copyfile(mdl,cast/filename)
        row=dict(style=role,hash=digest[:20],file=filename,sha=digest,bytes=compiled['bytes'],
                 stats=dict(triangles=sum(x['triangles'] for x in parts),parts=len(parts),
                            vertices=compiled['vertices'],textures=len(compiled['textures']),
                            bones=compiled['bones'],sequences=len(compiled['sequences'])),
                 motion='ual-retarget-v1',stride=stride,bones=compiled['bones'],sequences=17,
                 turnMotion='cmu-69-17',turnDuration=turn['duration'],turnHeading=turn['heading'])
        roster[i]=row; proof.append(dict(style=role,sha=digest,bytes=compiled['bytes'],stride=stride,
                                         contactSamples=len(contact),weightedVertices=compiled['multiweightVertices'],
                                         bones=compiled['bones'],sequences=17,triangles=row['stats']['triangles']))
    write(manifest,roster)
    approved={r['file'] for r in roster}
    for path in cast.glob('a_*.mdl'):
        if path.name not in approved: path.unlink()
    inventory=root/'shift-lab-manifest.json'; inv=read(inventory)
    inv['changedFiles']={k:v for k,v in inv['changedFiles'].items() if (root/k).is_file()}
    for file in cast.iterdir():
        if file.is_file(): inv['changedFiles'][file.relative_to(root).as_posix()]=sha(file)
    inv['files']=[dict(path=f.relative_to(root).as_posix(),bytes=f.stat().st_size,sha256=sha(f))
                  for f in sorted(root.rglob('*')) if f.is_file() and f!=inventory]
    write(inventory,inv)
    print(json.dumps(proof,indent=2))

if __name__=='__main__': main()

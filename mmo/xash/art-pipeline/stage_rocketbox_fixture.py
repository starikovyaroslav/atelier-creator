"""Isolated one-role Rocketbox fixture. Do not publish or overwrite stable cast."""
import sys,json,pathlib,hashlib,shutil,statistics
P,C=map(pathlib.Path,sys.argv[1:3]);role=sys.argv[3] if len(sys.argv)>3 else 'shift-guard';assert role in ('shift-guard','shift-ivo','shift-rem','shift-ration');styled=(P/'hive-material-bind.json').is_file()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cast=C/'xash/shift/cast'; mp=cast/'manifest.json'; rows=json.loads(mp.read_text())
for row in rows:
 p=cast/row['file'];assert sha(p)==row['sha'] and p.stat().st_size==row['bytes']
proof=json.loads((P/'compile-report.json').read_text());turn=json.loads((P/'turn-proof.json').read_text());g=json.loads((P/'gait-samples.json').read_text())
assert proof['status']==turn['status']=='pass' and len(proof['sequences'])==17
samples=[]
for k in ['Bip01 L Toe0','Bip01 R Toe0']:
 h=min(a[k][2] for a in g)
 samples.extend((b[k][1]-a[k][1])*24 for a,b in zip(g,g[1:]) if max(a[k][2],b[k][2])<h+.04 and b[k][1]>a[k][1])
stride=round(statistics.median(samples)*proof['sequences'][1]['duration'],3)
assert len(samples)>=10 and .5<=stride<=2.4
src=P/'worker-weighted.mdl';digest=sha(src);assert digest==proof['mdlSha256']
name='a_'+digest[:20]+'.mdl';shutil.copyfile(src,cast/name)
walk=(P/'cmu-walk-proof.json');motion='ual-retarget-v1'
if walk.exists():
 w=json.loads(walk.read_text());assert w['status']=='pass' and w['source']=='CMU 07_04 slow walk';motion='cmu-07-04-retarget-v1'
plant=(P/'cmu-planted-proof.json')
if plant.exists():
 q=json.loads(plant.read_text());assert q['status']=='pass' and q['source']=='CMU 07_04 slow walk';motion='cmu-07-04-planted-v1';stride=round(q['nativeActorStrideM'],3)
roleSource='Fire_Male_04'
if (P/'source-role.json').exists():
 source=json.loads((P/'source-role.json').read_text());assert source['status']=='source-import-pass';roleSource=source['role'];assert roleSource in ('Construction_Male_04','Chef_Female_01','Security_Male_01','Medical_Female_01')
 expected={'Construction_Male_04':'shift-ivo','Chef_Female_01':'shift-ration','Security_Male_01':'shift-guard','Medical_Female_01':'shift-ration'};assert role==expected[roleSource]
turnMotion=turn.get('motion','cmu-69-17')
if turnMotion=='rocketbox-female-left-90':
 assert roleSource=='Medical_Female_01' and role=='shift-ration' and turn['sourceSHA']=='240d68bd4ef3ab65a7307256fb733b16bd66b8e2c0e6a437d412cd157e1096c9'
 assert proof['sequences'][13]['source']=='Rocketbox_Female_Turn_90' and len(turn['heading'])==proof['sequences'][13]['frames']
 assert all(row['pairs']==0 for row in turn['samples'])
else:assert turnMotion=='cmu-69-17'
old=next(x for x in rows if x['style']==role)
rows[rows.index(old)]={'style':role,'hash':digest[:20],'file':name,'sha':digest,'bytes':proof['bytes'],'motion':motion,'stride':stride,'bones':proof['bones'],'sequences':17,'turnMotion':turnMotion,'turnDuration':turn['duration'],'turnHeading':turn['heading'],'provenance':'Microsoft Rocketbox '+roleSource+' MIT; '+('original industrial shader candidate' if styled else 'unstyled candidate only')}
if turnMotion=='rocketbox-female-left-90':next(x for x in rows if x['style']==role)['turnSourceSHA']=turn['sourceSHA']
mp.write_text(json.dumps(rows,indent=2)+'\n');(cast/old['file']).unlink()
invp=C/'shift-lab-manifest.json';inv=json.loads(invp.read_text())
inv['changedFiles']={k:v for k,v in inv['changedFiles'].items() if (C/k).is_file()}
for f in cast.iterdir():
 if f.is_file():inv['changedFiles'][f.relative_to(C).as_posix()]=sha(f)
inv['files']=[dict(path=f.relative_to(C).as_posix(),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(C.rglob('*')) if f.is_file() and f!=invp]
invp.write_text(json.dumps(inv,indent=2)+'\n')
print(json.dumps(dict(status='fixture-staged',role=role,file=name,stride=stride,contactSamples=len(samples),modelSHA=digest,files=len(inv['files']))))

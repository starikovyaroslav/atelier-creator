from pathlib import Path
import sys
if not (Path(__file__).parent/'inventory.py').exists():sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'vox-r44'))
from inventory import *
import argparse
cli=argparse.ArgumentParser(description='Assemble R45 isolated checked-stage patch from exact V82 and authored source; no native assets changed')
cli.add_argument('base',type=Path);cli.add_argument('output',type=Path);cli.add_argument('--source',type=Path,default=(Path(__file__).resolve().parents[1]/'source' if (Path(__file__).resolve().parents[1]/'source').is_dir() else Path(__file__).resolve().parents[2]/'view'));a=cli.parse_args()
D=a.base.resolve();O=a.output.resolve();source=a.source.resolve();assert D!=O and D not in O.parents and O not in D.parents and not O.exists()
p=verify(D);assert p['manifest']=='65f738841b0edf693e7580daf7e436790e65d33d5d6789dcad3bcc20b34bcbcc' and p['physicalFiles']==478
rt='xash/runtime/hive.js';css='xash/campaign.css';assert H(D/rt)=='a26566738229856b4244892bd205c59e61782e590b7f896779f74bee52f84521'
s=(D/rt).read_text();header='// mmo/xash/view/hive-chapter-runtime.mjs\n';lo=s.index(header);hi=s.index('// mmo/xash/view/',lo+len(header));chunk=s[lo:hi]
src=(source/'hive-chapter-runtime.mjs').read_text();helper=(source/'verdict-r45-folio.mjs').read_text();helper='\n'.join(l.removeprefix('export ') for l in helper.splitlines() if not l.startswith('import '))+'\n'
def rep(a,b):
 global chunk
 assert chunk.count(a)==1,(a[:120],chunk.count(a));chunk=chunk.replace(a,b)
rep('chapter, voxSession=null,voxTeam=null;', 'chapter, voxSession=null,voxTeam=null,folioSession=null;')
rep('layer.classList.remove("vox-workbench");','layer.classList.remove("vox-workbench","verdict-folio");')
rep("]}:{}), emit: (packet) => {","]}:layout.zoneId==='verdict'||layout.zoneId==='epilogue'?{presentation:verdictR45Presentation}:{}), emit: (packet) => {")
rep('voxSession?.close();voxSession=null;modal=packet.target;','voxSession?.close();voxSession=null;folioSession?.close();folioSession=null;modal=packet.target;')
a=src.index("if((layout.zoneId==='verdict'&&['docket'");b=src.index("if(layout.zoneId==='vox'&&packet.presentation&&mountVoxR40Archive",a)
hook=src[a:b].replace(',close});',',close:close2});')
rep("if(layout.zoneId==='vox'&&packet.presentation&&mountVoxR40Archive",hook+"if(layout.zoneId==='vox'&&packet.presentation&&mountVoxR40Archive")
rep("layer.classList.remove('vox-workbench');chapter.pause(false)","layer.classList.remove('vox-workbench','verdict-folio');chapter.pause(false)")
rep("if(modal&&layer.classList.contains('vox-workbench')&&e.code==='Tab')","if(modal&&(layer.classList.contains('vox-workbench')||layer.classList.contains('verdict-folio'))&&e.code==='Tab')")
out=s[:lo]+'// mmo/xash/view/verdict-r45-folio.mjs\n'+helper+'\n'+chunk+s[hi:]
assert out.count('class VerdictR45Session')==1 and out.count('function mountVerdictR45Folio')==1
shutil.copytree(D,O,copy_function=os.link);ign=['shift-lab-manifest.json','hive-build-manifest.json'];changed=set(ign+[rt,css])
for n in changed:(O/n).unlink()
(O/rt).write_text(out);assert (source/'campaign.css').read_bytes().startswith((D/css).read_bytes());(O/css).write_bytes((source/'campaign.css').read_bytes())
lab=json.load(open(D/ign[0]));lab.update(kind='private-r45-tribunal-order-offline',r45Base=p['manifest'],r45GameStatus='pending',changedFiles=[rt,css],files=inv(O,ign));dump(O/ign[0],lab)
m=json.load(open(D/ign[1]));m['files']=sorted(inv(O,ign[1:]),key=lambda e:e['path']);m['fileCount']=len(m['files']);m['totalBytes']=sum(x['bytes'] for x in m['files']);dump(O/ign[1],m)
q=verify(O);old={e['path']:e['sha256'] for e in inv(D)};v={e['path']:e['sha256'] for e in inv(O)};assert set(old)==set(v) and {k for k in old if old[k]!=v[k]}==changed
for k in old:assert ((D/k).stat().st_ino==(O/k).stat().st_ino)==(k not in changed)
assert verify(D)==p
q.update(parent=p['manifest'],unchangedPhysical=len(old)-len(changed),changedFromParent=sorted(changed),runtime=v[rt],css=v[css],deltaBytes=q['physicalBytes']-p['physicalBytes'],scope='Offline isolating exact V82 checked stage; actual and full esbuild unavailable/not yet done');print(json.dumps(q,indent=2))

from inventory import *
import argparse
cli=argparse.ArgumentParser(description='Rebuild exact R44 checked runtime from pinned V81 verified stage; no native assets changed');cli.add_argument('base',type=Path);cli.add_argument('output',type=Path);args=cli.parse_args();D=args.base.resolve();O=args.output.resolve();R=Path(__file__).resolve().parents[2];assert D!=O and D not in O.parents and O not in D.parents,'isolated output only';rt='xash/runtime/hive.js';p=verify(D);assert p['manifest']=='55f85de8ce3762989064fa2fff5a95b2ef07c2c187ec5e9f412a448e3e568055' and not O.exists();assert p['physicalFiles']==478
source=R/'view';assert H(source/'vox-r44-team.mjs')=='be05381610076fb52628a283cbe0ce8c0a5aa205eee52ef1481a5d2e18044b08' and H(source/'hive-chapter-runtime.mjs')=='85818046f790eea7b5b626313956b2326c02b668ca7d69da6b38d05272bb9c18';assert H(D/rt)=='a40c62225231d514a67fcdb7eec6522651f78b9bd36027960ee05c8cf0b902bf';s=(D/rt).read_text();orig=s;header='// mmo/xash/view/hive-chapter-runtime.mjs\n';a=s.index(header);z=s.index('// mmo/xash/view/',a+len(header));chunk=s[a:z];oldchunk=chunk
helper=(source/'vox-r44-team.mjs').read_text();helper='\n'.join(l.removeprefix('export ') for l in helper.splitlines())+'\n'
def rep(a,b):
 global chunk
 assert chunk.count(a)==1,(a[:120],chunk.count(a));chunk=chunk.replace(a,b)
rep('chapter, voxSession=null;', 'chapter, voxSession=null,voxTeam=null;')
rep("chapter = new NativeHiveChapter(layout, save, { storage,...(domain?{domain}:{}),...(layout.zoneId==='vox'?{presentation:voxR40Presentation}:{}),", "chapter = new NativeHiveChapter(layout.zoneId==='vox'?voxR44Layout(layout):layout, save, { storage,...(domain?{domain}:{}),...(layout.zoneId==='vox'?{presentation:s=>[...voxR40Presentation(s),...voxR44Presentation(s,voxTeam?.snapshot())]}:{}),")
rep("const d=chapterDialogue(layout.zoneId,modal,chapter.state);show('interaction',d.title,d.text);", "const team=layout.zoneId==='vox'&&packet.presentation?voxR44Dialogue(chapter.state,modal):null;const d=team??chapterDialogue(layout.zoneId,modal,chapter.state);const text=team&&modal==='report'?team.text+' '+voxR40Evidence(chapter.state).join(' '):d.text;show('interaction',d.title,text);")
rep('const role41=await prepareR41(layout.zoneId,roster3);const r41=role41?role41(fs,command):null;', 'const role41=await prepareR41(layout.zoneId,roster3);const r41=role41?role41(fs,command):null;\n const role44=await prepareVoxR44(layout.zoneId,roster3,chapter.state);voxTeam=role44?role44(fs,command):null;')
rep("if(r41?.(slot,now,chapter.motion.current(),modal===id2,!!menu2&&menu2!=='interaction'))continue;", "if(r41?.(slot,now,chapter.motion.current(),modal===id2,!!menu2&&menu2!=='interaction'))continue;\n      if(voxTeam?.submit(slot,now,chapter.state,chapter.motion.current(),modal==='tech-east'||modal==='tech-west',!!menu2&&menu2!=='interaction'))continue;")
rep('if(document.hidden){late37?.freeze?.();r41?.freeze?.();}', 'if(document.hidden){late37?.freeze?.();r41?.freeze?.();voxTeam?.freeze();}')
s=s[:a]+'// mmo/xash/view/vox-r44-team.mjs\n'+helper+'\n'+chunk+s[z:]
assert s.count('function prepareVoxR44(')==1 and s.count('const VOX44_PIN=')==1
shutil.copytree(D,O,copy_function=os.link);ign=['shift-lab-manifest.json','hive-build-manifest.json'];changed=set(ign+[rt]);
for n in changed:(O/n).unlink()
(O/rt).write_text(s);lab=json.load(open(D/ign[0]));lab.update(kind='private-r44-vox-living-team-offline',r44Base=p['manifest'],r44GameStatus='pending',changedFiles=[rt],files=inv(O,ign));dump(O/ign[0],lab);m=json.load(open(D/ign[1]));m['files']=sorted(inv(O,ign[1:]),key=lambda e:e['path']);m['fileCount']=len(m['files']);m['totalBytes']=sum(x['bytes'] for x in m['files']);dump(O/ign[1],m)
q=verify(O);old={e['path']:e['sha256'] for e in inv(D)};v={e['path']:e['sha256'] for e in inv(O)};assert set(old)==set(v) and {k for k in old if old[k]!=v[k]}==changed
for k in old:
 if k not in changed:assert (D/k).stat().st_ino==(O/k).stat().st_ino
 else:assert (D/k).stat().st_ino!=(O/k).stat().st_ino
assert verify(D)==p
assert q['manifest']=='d04eb8cf0e992a76b927670b078420a43abae494e01d94374bbf39dda6cde988' and q['shiftManifest']=='0d29e68775d73ac1ca999d0e8b59d9e36dddd10a3822a3be612204d791de735d' and v[rt]=='a26566738229856b4244892bd205c59e61782e590b7f896779f74bee52f84521'
q.update(parent=p['manifest'],unchangedPhysical=len(old)-len(changed),changedFromParent=sorted(changed),runtime=v[rt],deltaBytes=q['physicalBytes']-p['physicalBytes']);print(json.dumps(q,indent=2))

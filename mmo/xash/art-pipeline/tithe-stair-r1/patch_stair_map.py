"""Reproduce the two static storage brush coordinate changes from build_tithe.
No entity, quest, decoration, WAD, stair, railing or actor changes."""
import re,json,hashlib,sys
from pathlib import Path
src,out=map(Path,sys.argv[1:]);s=src.read_text();line=s.index('\n}\n{\n"classname" "func_detail"');body=s[:line];rest=s[line:];blocks=list(re.finditer(r'\{\n(?:\([^\n]*\n){6}\}',body));changed=[]
for m in blocks:
 b=m.group();pts=[tuple(map(int,x)) for x in re.findall(r'\( (-?\d+) (-?\d+) (-?\d+) \)',b)];xs,ys,zs=map(set,zip(*pts))
 if xs=={493,587} and ys=={173,259} and zs=={0,76}:mp={493:round((16.65-1.3)*36),587:round((16.65+1.3)*36)}
 elif xs=={491,589} and ys=={171,261} and zs=={74,77}:mp={491:round((16.65-1.35)*36),589:round((16.65+1.35)*36)}
 else:continue
 new=re.sub(r'\( (-?\d+) (-?\d+) (-?\d+) \)',lambda q:f'( {mp[int(q[1])]} {q[2]} {q[3]} )',b);changed.append((m.start(),m.end(),b,new,mp))
assert len(changed)==2
for i,j,b,new,mp in reversed(changed):body=body[:i]+new+body[j:]
result=body+rest;assert len(s.splitlines())==len(result.splitlines());diff=[(i,x,y) for i,(x,y) in enumerate(zip(s.splitlines(),result.splitlines())) if x!=y];assert len(diff)==12 and result[line+len(body)-line:]==rest
out.write_text(result);print(json.dumps(dict(status='two-static-storage-brushes-only',sourceSha256=hashlib.sha256(s.encode()).hexdigest(),resultSha256=hashlib.sha256(result.encode()).hexdigest(),physicalPlanesChanged=len(diff),otherLinesExact=True,entityAndAllDetailBytesExact=True,oldCenter=[15,-6],newCenter=[16.65,-6],diff=diff,brushes=[{'old':b,'new':n,'xNativeMap':mp} for _,_,b,n,mp in changed]),indent=2))

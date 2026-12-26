import json
from pathlib import Path
r=Path(__file__).resolve().parent;x=json.load(open(r/'shaft-source-air.proof.json'));rows={a['id']:a for a in x['rows']};ids=['shift_spot_0','shift_spot_1','shift_spot_2','shift_spot_11','shift_spot_12'];ops=[.28,.28,.29,.34,.34];f=lambda v:format(float(v),'.8f')+'f';vec=lambda a:'{'+','.join(f(x) for x in a)+'}'
lines=['// Generated from original native BSP source fixture/ring audit; no gameplay geometry.','#pragma once','struct AuthorityShaft{float top[3],bottom[3],u[3],v[3],axis[3],topRadius,bottomRadius,color[3],opacity;};','static constexpr AuthorityShaft kAuthorityShafts[]={']
for n,op in zip(ids,ops):
 a=rows[n];assert a['status']=='PASS';lines.append('    { '+','.join([vec(a['top']),vec(a['bottom']),vec(a['basis'][0]),vec(a['basis'][1]),vec(a['normal']),f(a['topRadius']),f(a['bottomRadius']),vec([c/255 for c in a['sourceColor']]),f(op)])+' }, // '+n)
lines+=['};','static constexpr int kAuthorityPrimaryCount=3;','static constexpr int kAuthorityShaftCount=5;'];(r/'hive_authority_shafts_layout.h').write_text('\n'.join(lines)+'\n')

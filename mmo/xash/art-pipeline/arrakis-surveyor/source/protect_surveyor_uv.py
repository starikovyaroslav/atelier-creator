from pathlib import Path
src=Path('audit_surveyor_uv.py').read_text();exec(src[:src.index('print(json.dumps')])
from PIL import ImageFilter
mask=Image.new('L',(ww,h));dr=ImageDraw.Draw(mask)
for ids in [handIds,footIds]:
 wt=(w*np.isin(js,ids)).sum(1)
 for t in tri[wt[tri].mean(1)>.5]:dr.polygon([tuple(np.rint(q*[ww-1,h-1]).astype(int)) for q in uv[t]],fill=255)
mp=np.array(mask.filter(ImageFilter.MaxFilter(9)))>0
restored=authored.copy();restored[mp]=original[mp];out=P/'worker-native/m102_body-protected.png';Image.fromarray(restored).save(out)
print('protected',int(mp.sum()),'restored',int((delta&mp).sum()))

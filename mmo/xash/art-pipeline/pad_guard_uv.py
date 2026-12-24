"""Fit guard's original opaque atlas to a native texture filter: preserve
painted source texels, fill black unused edge bleed with nearest same atlas
colour, and repair only narrow black gaps on the actual source UV coverage.
No new art, mask/alpha modifications, or inferred texture synthesis.
"""
import argparse,json,pathlib,hashlib
from PIL import Image,ImageDraw
import numpy as np
from scipy.ndimage import distance_transform_edt

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pad(source,root):
 s=json.loads(source.read_text());m=next(m for m in s['meshes'] if m['name']=='hiveGuard');p=root/f"atelier_mat_{m['texture']:02d}.png";im=Image.open(p).convert('RGBA');a=np.array(im);h,w=a.shape[:2];assert np.all(a[:,:,3]==255),'opaque plates only'
 uv=np.array(m['uv']).reshape(-1,2);faces=np.array(m['indices']).reshape(-1,3)
 mask=Image.new('1',(w,h));draw=ImageDraw.Draw(mask)
 for tri in faces:draw.polygon([(float(uv[j,0]*(w-1)),float((1-uv[j,1])*(h-1))) for j in tri],fill=1)
 coverage=np.array(mask);black=a[:,:,:3].max(axis=2)<=4
 dist,nearest=distance_transform_edt(black,return_indices=True)
 # Exactly 8-pixel bleed margin, 4-pixel seam only where UV triangles
 # actually cover the texel. Deep intentionally black areas stay black.
 change=black&((~coverage&(dist<=8))|(coverage&(dist<=4)))
 old=a.copy();a[change,:3]=old[nearest[0][change],nearest[1][change],:3];assert np.array_equal(old[~change],a[~change]) and np.array_equal(old[:,:,3],a[:,:,3])
 before=sha(p);Image.fromarray(a).save(p);report={'status':'pass','sourceHash':sha(source),'atlasBefore':before,'atlasAfter':sha(p),'coveragePixels':int(coverage.sum()),'blackInsideBefore':int((coverage&black).sum()),'blackInsideAfter':int((coverage&(a[:,:,:3].max(axis=2)<=4)).sum()),'seamChanged':int((change&coverage).sum()),'paddingChanged':int((change&~coverage).sum()),'alphaUnchanged':True,'paintedUnchanged':True}
 (root/'guard-uv-padding.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('root',type=pathlib.Path);a=p.parse_args();pad(a.source,a.root)

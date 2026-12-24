"""Verify generated texture inventory, periodic color/height seams and
normal vector encoding. Renderer evidence remains a separate native QA."""
import argparse,json,hashlib,math
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
from shift_materials import MATS

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def edges(img):
    w,h=img.size
    a=ImageChops.difference(img.crop((0,0,1,h)),img.crop((w-1,0,w,h)))
    b=ImageChops.difference(img.crop((0,0,w,1)),img.crop((0,h-1,w,h)))
    return max(ImageStat.Stat(a).mean+ImageStat.Stat(b).mean)
def check(root):
    data=json.loads((root/'manifest.json').read_text());assert {x['material'] for x in data}==set(MATS)
    total=0;report=[]
    for row in data:
        name=row['material']; entries={e['name']:e for e in row['files']}
        for file,e in entries.items():
            p=root/file;assert p.is_file() and sha(p)==e['sha256'] and p.stat().st_size==e['bytes'];assert p.stat().st_size<=4*1024*1024;total+=p.stat().st_size
        d=Image.open(root/(name+'.tga')).convert('RGB');n=Image.open(root/(name+'_normal.tga')).convert('RGB');h=Image.open(root/(name+'_height.png')).convert('L')
        assert d.size==n.size==h.size==(row['size'],row['size'])
        assert edges(d)<=1 and edges(h)<=1,(name,edges(d),edges(h))
        assert h.getextrema()[1]-h.getextrema()[0]>10,name
        # Quantized RGB tangent vectors must be approximately normalized.
        normal=n.resize((24,24),Image.Resampling.NEAREST);lengths=[]
        for q in list(normal.getdata()):
            v=[x/127.5-1 for x in q];lengths.append(math.sqrt(sum(x*x for x in v)))
        assert max(lengths)<=1.03 and min(lengths)>.75,name
        report.append({'material':name,'size':row['size'],'diffuseSeamMean':edges(d),'heightSeamMean':edges(h),'heightRange':h.getextrema()})
    assert total<30*1024*1024,total
    return {'materials':len(data),'bytes':total,'rows':report}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);a=p.parse_args();print(json.dumps(check(a.root),indent=2))

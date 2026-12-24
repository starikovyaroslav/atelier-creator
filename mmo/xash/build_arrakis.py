"""Original desert basin, directional sand grain and normal maps, native
sealed horizon. The far sand field is physically separated from the walkable
rock terrace; the Shai-Hulud scene never intersects the player's route.
"""
import argparse,math,random,json,hashlib,subprocess
from pathlib import Path
from struct import pack
from PIL import Image,ImageDraw
from build_map import box,point,entity
from build_material_lab import miptex
ROOT=Path(__file__).resolve().parent
MATS={'AR_SAND':(181,132,81),'AR_ROCK':(118,91,67),'AR_PLASTER':(176,154,115),'AR_COPPER':(97,72,49),'AR_DARK':(48,58,63),'SKY':(176,173,155)}
def material(name,base,n=512):
    rng=random.Random(name);height=[[0]*n for _ in range(n)];im=Image.new('RGB',(n,n));p=im.load()
    for y in range(n):
        for x in range(n):
            u,v=x/n,y/n
            if name=='AR_SAND':h=math.sin(2*math.pi*(v*11+u*2+.23*math.sin(u*2*math.pi*3)))*7+math.sin(2*math.pi*(u+v)*3)*2+rng.uniform(-2.5,2.5)
            elif name=='AR_ROCK':h=6*math.sin(2*math.pi*(v*8+.4*math.sin(u*2*math.pi*3)))+4*math.cos(2*math.pi*(u*5+v*2))+rng.uniform(-6,6)
            elif name in ('AR_PLASTER','AR_COPPER','AR_DARK'):h=(0 if y%128>4 else -18)+rng.uniform(-4,4)+math.sin(u*2*math.pi*8)*2
            else:h=0
            height[y][x]=h;p[x,y]=tuple(max(0,min(255,round(c+h*1.1))) for c in base)
    norm=Image.new('RGB',(n,n));q=norm.load()
    for y in range(n):
        for x in range(n):
            dx=(height[y][(x+1)%n]-height[y][(x-1)%n])/30;dy=(height[(y+1)%n][x]-height[(y-1)%n][x])/30;l=math.sqrt(dx*dx+dy*dy+1)
            q[x,y]=(round(127.5*(1-dx/l)),round(127.5*(1+dy/l)),round(127.5*(1+1/l)))
    return im,norm
def ramp(x0,x1,z0,z1,h0,h1,base,mat):
    # Convex wedge using native box winding. Sloped top across world z.
    x,y,z=point(x0,z1,base);X,Y,Z=point(x1,z0,h0);Z0=round(h1*36);Z1=round(h0*36)
    faces=[((x,y,z),(x,Y,z),(x,Y,Z1)),((X,y,z),(X,y,Z0),(X,Y,Z1)),((x,y,z),(x,y,Z0),(X,y,Z0)),((x,Y,z),(X,Y,z),(X,Y,Z1)),((x,y,z),(X,y,z),(X,Y,z)),((x,y,Z0),(x,Y,Z1),(X,Y,Z1))]
    return '{\n'+'\n'.join(' '.join('( %d %d %d )'%p for p in f)+f' {mat} 0 0 0 2 2' for f in faces)+'\n}'
def main(out,tools):
    out.mkdir(parents=True,exist_ok=True);mats=out/'materials';mats.mkdir(exist_ok=True);sky=out/'sky';sky.mkdir(exist_ok=True)
    manifest=[];chunks=[];entries=[];pos=12
    for name,base in MATS.items():
        a,n=material(name,base,256 if name=='SKY' else 512)
        for suffix,im in [('',a),('_normal',n)]:
            path=mats/(name+suffix+'.tga');im.save(path);manifest.append({'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size})
        tex=miptex(name,a);chunks.append(tex);entries.append(pack('<iiiBBH16s',pos,len(tex),len(tex),67,0,0,name.encode()));pos+=len(tex)
    (out/'arrakis.wad').write_bytes(pack('<4sii',b'WAD3',len(entries),pos)+b''.join(chunks)+b''.join(entries))
    (mats/'manifest.json').write_text(json.dumps(manifest,indent=2))
    for side in ('bk','dn','ft','lf','rt','up'):
        im=Image.new('RGB',(256,256));d=ImageDraw.Draw(im)
        for y in range(256):
            a=y/255 if side not in ('up','dn') else (0 if side=='up' else 1)
            c=tuple(round(v+(u-v)*a) for v,u in zip((102,139,161),(227,190,141)))
            d.line((0,y,255,y),fill=c)
        if side=='ft':
            d.ellipse((164,38,206,80),fill=(252,230,169))
        im.save(sky/('arrakis'+side+'.tga'))
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "arrakis.wad"','"skyname" "arrakis"','"message" "ARRAKIS BASIN"']
    def B(x,z,y,m):world.append(box(point(x[0],z[1],y[0]),point(x[1],z[0],y[1]),m))
    B([-46,46],[-63,47],[-2,-.05],'AR_SAND');B([-46,46],[-63,47],[34,35],'SKY')
    for x in ([-46,-45],[45,46]):B(x,[-63,47],[-.05,34],'SKY')
    for z in ([-63,-62],[46,47]):B([-45,45],z,[-.05,34],'SKY')
    # Solid rock terrace fills near ground; distant dunes are sloped brushes.
    B([-45,45],[-29,46],[-.05,0],'AR_ROCK')
    for x0,x1,z0,peak,z1,h in [(-44,-12,-62,-57,-50,5),(-18,18,-62,-58,-53,7),(14,45,-62,-56,-51,6),(-45,-27,-48,-41,-33,3.8),(26,45,-48,-40,-32,4.7)]:
        world.append(ramp(x0,x1,z0,peak,.08,h,-.05,'AR_SAND'));world.append(ramp(x0,x1,peak,z1,h,.08,-.05,'AR_SAND'))
    # Parapet separates safe observer from far field. Rock shelter and shade
    # structures leave direct, dry paths around their central support.
    B([-45,45],[-30,-29],[0,1.35],'AR_ROCK')
    for x in ([-25,-24],[-12,-11]):B(x,[4,12],[0,4.4],'AR_PLASTER')
    B([-25,-11],[4,12],[4.2,4.6],'AR_COPPER')
    B([-24,-12],[3.7,4.1],[0,3.6],'AR_ROCK')
    for x in ([-20,-19],[-7,-6]):B(x,[22,31],[0,5.0],'AR_PLASTER')
    B([-20,-6],[22,31],[4.7,5.2],'AR_PLASTER')
    for x in ([15,16],[25,26]):B(x,[-18,-11],[0,4.8],'AR_PLASTER')
    B([15,26],[-18,-11],[4.5,4.9],'AR_COPPER')
    # Smooth, monumental walls at the departure terrace.
    for x in ([-9,-4],[4,9]):B(x,[-28,-26],[0,7.5],'AR_PLASTER')
    B([-9,9],[-28,-26],[6.9,7.7],'AR_PLASTER')
    l=json.loads((ROOT/'view/arrakis-layout.json').read_text())
    for p in l['heroProps'].values():
        f=p['foundation'];B(f['x'],f['z'],f['y'],'AR_DARK');B(f['x'],f['z'],[f['y'][1],f['y'][1]+.06],'AR_COPPER')
    world.append('}');x,y,z=l['spawn'];world.append(entity('info_player_start',origin=' '.join(map(str,point(x,z,y))),angle=90))
    world.append(entity('light_environment',origin='0 0 1000',angle=120,pitch=-45,_light='242 203 157 220'))
    for x,z,y,c,p in [(0,35,10,'239 205 166',650),(-13,25,4,'245 194 132',300),(13,21,5,'190 215 215',300),(-18,8,3,'153 190 209',280),(0,-7,6,'240 207 159',500),(18,-12,4,'181 221 220',350),(0,-45,18,'250 204 146',1100)]:
        world.append(entity('light',origin=' '.join(map(str,point(x,z,y))),_light=f'{c} {p}'))
    (out/'arrakis_basin.map').write_text('\n'.join(world)+'\n',encoding='ascii')
    if tools:
        for tool,args in [('hlcsg',['-wadinclude','arrakis.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:
            subprocess.run([str((tools/tool).resolve()),*args,'arrakis_basin.map'],cwd=out,check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--tools',type=Path);args=ap.parse_args();main(args.output,args.tools)

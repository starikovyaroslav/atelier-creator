"""Original desert basin, directional sand grain and normal maps, native
sealed horizon. The far sand field is physically separated from the walkable
rock terrace; the Shai-Hulud scene never intersects the player's route.
"""
import argparse,math,random,json,hashlib,subprocess
from pathlib import Path
from struct import pack
from PIL import Image,ImageDraw,ImageFilter
from build_map import box,point,entity
from build_material_lab import miptex
ROOT=Path(__file__).resolve().parent
MATS={'AR_SAND':(181,132,81),'AR_ROCK':(118,91,67),'AR_PLASTER':(176,154,115),'AR_COPPER':(97,72,49),'AR_DARK':(48,58,63),'SKY':(176,173,155)}
def material(name,base,n=512):
    if name in ('AR_ROCK','AR_SAND'):
        # Original generated source. Derive a bounded height proxy from
        # fine-scale luminance only; this is not a measured PBR scan.
        source=ROOT/'art-source'/('arrakis-sandstone.png' if name=='AR_ROCK' else 'arrakis-sand-ripples.jpg')
        a=Image.open(source).convert('RGB').resize((n,n),Image.Resampling.LANCZOS)
        lum=a.convert('L');lo=lum.filter(ImageFilter.GaussianBlur(9));v=lum.load();b=lo.load()
        h=[[max(-20,min(20,v[x,y]-b[x,y])) for x in range(n)] for y in range(n)]
        norm=Image.new('RGB',(n,n));q=norm.load()
        for y in range(n):
            for x in range(n):
                dx=(h[y][(x+1)%n]-h[y][(x-1)%n])/40;dy=(h[(y+1)%n][x]-h[(y-1)%n][x])/40;l=math.sqrt(dx*dx+dy*dy+1)
                q[x,y]=(round(127.5*(1-dx/l)),round(127.5*(1+dy/l)),round(127.5*(1+1/l)))
        return a,norm
    rng=random.Random(name);height=[[0]*n for _ in range(n)];im=Image.new('RGB',(n,n));p=im.load()
    for y in range(n):
        for x in range(n):
            u,v=x/n,y/n
            if name=='AR_SAND':h=math.sin(2*math.pi*(v*11+u*2+.23*math.sin(u*2*math.pi*3)))*7+math.sin(2*math.pi*(u+v)*3)*2+rng.uniform(-2.5,2.5)
            elif name=='AR_ROCK':h=3.8*math.sin(2*math.pi*(v*2+.31*math.sin(u*2*math.pi*3)))+2.5*math.cos(2*math.pi*(u*3+v*2))+1.6*math.sin(2*math.pi*(u*11-v*9))+rng.uniform(-1.8,1.8)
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
def tri_prism(vertices,base,mat):
    # Vertices [world x,z,height] -> native points; orient the triangle
    # counter-clockwise in the native XY plane and slope only the top.
    top=[point(x,z,y) for x,z,y in vertices]
    det=(top[1][0]-top[0][0])*(top[2][1]-top[0][1])-(top[1][1]-top[0][1])*(top[2][0]-top[0][0])
    if det<0:top[1],top[2]=top[2],top[1]
    bottom=[(x,y,round(base*36)) for x,y,_ in top]
    faces=[tuple(bottom),tuple(reversed(top))]
    for i in range(3):
        j=(i+1)%3;faces.append((bottom[i],top[i],top[j]))
    return '{\n'+'\n'.join(' '.join('( %d %d %d )'%p for p in f)+f' {mat} 0 0 0 4 4' for f in faces)+'\n}'
def main(out,tools):
    out.mkdir(parents=True,exist_ok=True);mats=out/'materials';mats.mkdir(exist_ok=True);sky=out/'sky';sky.mkdir(exist_ok=True)
    manifest=[];chunks=[];entries=[];pos=12
    for name,base in MATS.items():
        a,n=material(name,base,256 if name=='SKY' else 1024 if name=='AR_ROCK' else 512)
        for suffix,im in [('',a),('_normal',n)]:
            path=mats/(name+suffix+'.tga');im.save(path);manifest.append({'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size})
        tex=miptex(name,a);chunks.append(tex);entries.append(pack('<iiiBBH16s',pos,len(tex),len(tex),67,0,0,name.encode()));pos+=len(tex)
    (out/'arrakis.wad').write_bytes(pack('<4sii',b'WAD3',len(entries),pos)+b''.join(chunks)+b''.join(entries))
    (mats/'manifest.json').write_text(json.dumps(manifest,indent=2))
    for side in ('bk','dn','ft','lf','rt','up'):
        im=Image.new('RGB',(256,256));d=ImageDraw.Draw(im)
        for y in range(256):
            a=y/255 if side not in ('up','dn') else (0 if side=='up' else 1)
            c=tuple(round(v+(u-v)*a) for v,u in zip((137,153,155),(227,191,144)))
            d.line((0,y,255,y),fill=c)
        if side=='ft':
            for r in range(43,15,-1):
                a=(43-r)/28
                c=tuple(round(v+(u-v)*a) for v,u in zip((165,166,156),(248,224,173)))
                d.ellipse((184-r,58-r,184+r,58+r),fill=c)
        im.save(sky/('arrakis'+side+'.tga'))
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "arrakis.wad"','"skyname" "arrakis"','"message" "ARRAKIS BASIN"']
    def B(x,z,y,m,scale=1):
        b=box(point(x[0],z[1],y[0]),point(x[1],z[0],y[1]),m)
        if scale!=1:b=b.replace(f'{m} 0 0 0 1 1',f'{m} 0 0 0 {scale} {scale}')
        world.append(b)
    B([-46,46],[-63,47],[-2,-.05],'AR_SAND');B([-46,46],[-63,47],[34,35],'SKY')
    for x in ([-46,-45],[45,46]):B(x,[-63,47],[-.05,34],'SKY')
    for z in ([-63,-62],[46,47]):B([-45,45],z,[-.05,34],'SKY')
    # Solid rock terrace fills near ground; distant dunes are sloped brushes.
    B([-45,45],[-29,46],[-.05,0],'AR_ROCK',4)
    # Connected triangular brush heightfield. Broad dunes overlap in
    # silhouette and avoid rectangular hill blocks. Behind the parapet.
    xs=[-45,-35,-24,-12,0,12,24,35,45];zs=[-62,-55,-48,-41,-34,-30]
    def dune(x,z):
        side=min(1,(abs(x)/32)**1.8)
        broad=2.4+2.4*math.sin((x/15+z/11)*1.2)+1.6*math.cos((z+52)/5)
        edge=.45 if z>=-34 else 1
        return max(.12,min(7.2,(broad+side*1.7)*edge))
    for ix in range(len(xs)-1):
        for iz in range(len(zs)-1):
            x,X=xs[ix:ix+2];z,Z=zs[iz:iz+2]
            a,b,c,d=[(xx,zz,dune(xx,zz)) for xx,zz in [(x,z),(X,z),(X,Z),(x,Z)]]
            world.append(tri_prism([a,b,c],-.05,'AR_SAND'));world.append(tri_prism([a,c,d],-.05,'AR_SAND'))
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
    for x in ([-39,-34],[-26,-21]):B(x,[-28,-26],[0,7.5],'AR_PLASTER')
    B([-39,-21],[-28,-26],[6.9,7.7],'AR_PLASTER')
    B([-39.35,-33.65],[-25.95,-25.65],[0,.42],'AR_COPPER');B([-26.35,-20.65],[-25.95,-25.65],[0,.42],'AR_COPPER')
    for x in (-38,-36,-24,-22):B([x-.18,x+.18],[-26.3,-25.72],[.4,7.6],'AR_COPPER')
    for x in (-19,-8,16,25):
        for y in (1.3,2.6,3.9):B([x-.12,x+.12],[21.8,22.0] if x<0 else [-11.1,-10.9],[y,y+.15],'AR_DARK')
    # Stone flanks establish nearer silhouettes without blocking authored
    # arrival / water / shelter / lookout / station routes.
    for x,z,w,h in [(-38,24,5,4),(-37,5,6,5),(-38,-14,5,6),(37,22,5,4),(37,1,6,5),(36,-17,7,6)]:
        B([x-w/2,x+w/2],[z-3,z+3],[0,h*.46],'AR_ROCK',3)
        B([x-w*.37,x+w*.40],[z-2,z+2],[h*.46,h*.78],'AR_ROCK',3)
        B([x-w*.21,x+w*.27],[z-1.3,z+1.3],[h*.78,h],'AR_ROCK',3)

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

"""P1 Material/Space Lab: original sealed BSP, external texture probes and
engine-native steps/deck/door. It is an isolated experiment, NOT a campaign map.
All geometry is authored from the reviewed material-lab layout contract."""
import argparse, json, math, random, subprocess
from pathlib import Path
from struct import pack
from PIL import Image, ImageDraw, ImageFilter
from build_map import box, entity, point

ROOT=Path(__file__).resolve().parent
LAYOUT=json.loads((ROOT/'view/lab-layout.json').read_text())
MAP=LAYOUT['map']
MATS={
 'LAB_METAL':((76,79,78),(32,38,39),(137,143,137)),
 'LAB_CONCRETE':((91,89,80),(45,47,44),(125,122,111)),
 'LAB_PAINT':((47,72,71),(24,34,36),(136,104,55)),
 'LAB_CLOTH':((83,58,42),(45,33,26),(122,91,62)),
 'LAB_GLASS':((20,45,49),(7,23,29),(50,102,105)),
 'LAB_SIGNAL':((48,32,23),(19,19,19),(235,157,47)),
}
def brush(x,z,y,material):
    return box(point(x[0],z[1],y[0]),point(x[1],z[0],y[1]),material)
def material(name,size):
    base,dark,light=MATS[name]; rng=random.Random(name)
    image=Image.new('RGB',(size,size),base); height=Image.new('L',(size,size),128)
    d=ImageDraw.Draw(image); h=ImageDraw.Draw(height); scale=size/512
    def line(seq,color,width,depth=125):
        seq=tuple(round(v*scale) for v in seq);d.line(seq,fill=color,width=max(1,round(width*scale)));h.line(seq,fill=depth,width=max(1,round(width*scale)))
    if name in ('LAB_METAL','LAB_PAINT','LAB_SIGNAL','LAB_GLASS'):
        for v in range(0,512,128):
            line((0,v,512,v),dark,8,68);line((0,v+8,512,v+8),light,2,176)
            for x in (10,502):d.ellipse(tuple(round(c*scale) for c in (x-3,v+15,x+3,v+21)),fill=light)
    if name=='LAB_METAL':
        for x in range(5,512,9):line((x,0,x,512),tuple(max(0,v-rng.randrange(6)) for v in base),1,132)
    if name=='LAB_CONCRETE':
        for v in range(0,512,128):
            line((0,v,512,v),dark,3,92)
            for x in range(-64 if v%256 else 0,512,128):line((x,v,x,v+128),dark,3,92)
    if name=='LAB_CLOTH':
        for v in range(0,512,4):
            line((0,v,512,v),dark,1,112);line((v,0,v,512),light,1,144)
    if name=='LAB_GLASS':
        for x in range(0,512,128):line((x,0,x,512),dark,12,72);line((x+9,0,x+9,512),light,2,172)
    if name=='LAB_SIGNAL':
        for v in range(32,512,128):line((22,v,106,v),light,14,180);line((150,v,234,v),light,14,180)
    # Periodic noise; generated from a fixed seed, no source images or third-party IP.
    pix=image.load()
    for i in range(size*size//3):
        x=rng.randrange(size);y=rng.randrange(size);n=rng.randint(-13,13);pix[x,y]=tuple(max(0,min(255,c+n)) for c in pix[x,y])
    src=height.filter(ImageFilter.GaussianBlur(max(.5,scale))).load()
    norm=Image.new('RGB',(size,size));np=norm.load()
    for y in range(size):
        for x in range(size):
            dx=(src[(x+1)%size,y]-src[(x-1)%size,y])/38;dy=(src[x,(y+1)%size]-src[x,(y-1)%size])/38
            ln=math.sqrt(dx*dx+dy*dy+1);np[x,y]=(round(127.5*(1-dx/ln)),round(127.5*(1+dy/ln)),round(127.5*(1+1/ln)))
    # A deliberately broad diagnostic relief on the paint sample: the diffuse
    # stays the same in A/B while the real normal vector changes with the light.
    if name=='LAB_PAINT':
        for y in range(size):
            for x in range(size):
                nx=.62*math.sin(x/size*2*math.pi*8)
                ny=.30*math.sin(y/size*2*math.pi*4)
                nz=math.sqrt(1-nx*nx-ny*ny)
                np[x,y]=(round(127.5*(1+nx)),round(127.5*(1+ny)),round(127.5*(1+nz)))
    return image,norm,height
def miptex(name,image):
    pal=image.resize((128,128),Image.Resampling.LANCZOS).quantize(colors=256)
    palette=bytes(pal.getpalette()[:768]).ljust(768,b'\0')
    levels=[pal.resize((128>>i,128>>i),Image.Resampling.NEAREST).tobytes() for i in range(4)]
    offsets=[];offset=40
    for level in levels:offsets.append(offset);offset+=len(level)
    return pack('<16s6I',name.encode(),128,128,*offsets)+b''.join(levels)+pack('<H',256)+palette+b'\0\0'
def generate(out):
    out.mkdir(parents=True,exist_ok=True);materials=out/'lab-materials';materials.mkdir(exist_ok=True)
    chunks=[];entries=[];pos=12
    for name in MATS:
        diffuse,normal,height=material(name,512)
        diffuse.save(materials/(name+'.tga'));normal.save(materials/(name+'_normal.tga'));height.save(materials/(name+'_height.png'))
        if name=='LAB_SIGNAL':
            lum=diffuse.point(lambda c:c)
            lp=lum.load()
            for yy in range(lum.height):
                for xx in range(lum.width):
                    r,g,b=lp[xx,yy];lp[xx,yy]=(r,g,b) if r>150 and g>95 else (0,0,0)
            lum.save(materials/(name+'_luma.tga'))
        data=miptex(name,diffuse);chunks.append(data);entries.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    (out/'lab.wad').write_bytes(pack('<4sii',b'WAD3',len(entries),pos)+b''.join(chunks)+b''.join(entries))
    # sealed world: actual solid brushes, not decorative/illusionary geometry
    walls=[
      ([-10.8,10.8],[-13.8,13.8],[-.8,0],'LAB_CONCRETE'),
      ([-10.8,10.8],[-13.8,13.8],[9,9.8],'LAB_METAL'),
      ([-10.8,-10],[-13,13],[0,9],'LAB_CONCRETE'),
      ([10,10.8],[-13,13],[0,9],'LAB_CONCRETE'),
      ([-10.8,10.8],[-13.8,-13],[0,9],'LAB_METAL'),
      ([-10.8,10.8],[13,13.8],[0,9],'LAB_METAL'),
    ]
    s=LAYOUT['stair'];d=LAYOUT['deck'];door=LAYOUT['door'];lift=LAYOUT['lift']
    for i in range(s['steps']):
        start=s['zStart']+(s['zEnd']-s['zStart'])*i/s['steps'];end=s['zStart']+(s['zEnd']-s['zStart'])*(i+1)/s['steps']
        walls.append((s['x'],[end,start],[0,s['rise']*(i+1)/s['steps']],'LAB_METAL'))
    walls.append((d['x'],d['z'],d['y'],'LAB_PAINT'))
    # railing solid at edges, no railing across the stair access
    walls.extend([([-5,-4.8],[-6,0],[3,4.0],'LAB_METAL'),([-5,6],[-6,-5.8],[3,4.0],'LAB_METAL'),([5.8,6],[-6,0],[3,4.0],'LAB_METAL'),([-5,-3],[-.2,0],[3,4.0],'LAB_METAL'),([-1,3],[-.2,0],[3,4.0],'LAB_METAL')])
    # Cross-floor door on west: divider creates a real closed route.
    walls.extend([([-10,-9],[0,.28],[0,3.8],'LAB_METAL'),([-5.2,-5],[0,.28],[0,3.8],'LAB_METAL'),([-9,-5.2],[0,.28],[2.9,3.8],'LAB_METAL')])
    # six equal panels on a common north wall, aligned for comparative light tests.
    for i,name in enumerate(MATS):
        x=-9.5+i*3.1;walls.append(([x,x+2.7],[-12.95,-12.7],[.25,3.1],name))
    for x in (-8,8):
        for z in (-10,10):walls.append(([x-.28,x+.28],[z-.28,z+.28],[0,9],'LAB_METAL'))
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "lab.wad"','"message" "HIVE MATERIAL AND SPACE LAB"']+[brush(*q) for q in walls]+['}']
    world+=['{','"classname" "func_door"','"angle" "-1"','"speed" "96"','"wait" "4"','"spawnflags" "256"','"lip" "0"',brush(door['x'],door['z'],door['y'],'LAB_SIGNAL'),'}']
    world+=['{','"classname" "func_plat"','"speed" "80"',f'"height" "{round(lift["travel"]*36)}"','"sounds" "0"',brush(lift['x'],lift['z'],lift['y'],'LAB_PAINT'),'}']
    x,y,z=LAYOUT['spawn'];world.append(entity('info_player_start',origin=' '.join(map(str,point(x,z,y))),angle=90))
    for x,z,y,col,power in [(-7,9,6,'215 173 119',280),(6,5,6,'180 208 220',320),(0,-3,7,'228 222 205',350),(-7,-10,4,'255 183 106',260),(6,-10,4,'135 185 220',260),(0,-10,4,'234 234 228',290),(0,-3,1.8,'173 144 107',130)]:
        world.append(entity('light',origin=' '.join(map(str,point(x,z,y))),_light=col+' '+str(power)))
    (out/(MAP+'.map')).write_text('\n'.join(world)+'\n',encoding='ascii')
    (out/'lab-layout.json').write_text(json.dumps(LAYOUT,indent=2),encoding='utf8')
def compile_map(out,tools):
    for tool,args in [('hlcsg',['-wadinclude','lab.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:
        subprocess.run([str((tools/tool).resolve()),*args,MAP+'.map'],cwd=out,check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=ROOT/'.build/lab');ap.add_argument('--tools',type=Path);args=ap.parse_args()
    generate(args.output)
    if args.tools:compile_map(args.output,args.tools)

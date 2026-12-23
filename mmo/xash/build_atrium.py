"""P2 atrium spatial blockout: original BSP brush geometry based on the
approved architecture direction. Builds a vertical native game area,
never a concept image masquerading as geometry."""
import argparse,json,math,subprocess,hashlib
from pathlib import Path
from struct import pack
from build_map import box, entity, point
from build_material_lab import miptex
from atrium_materials import authored
ROOT=Path(__file__).resolve().parent
LAYOUT=json.loads((ROOT/'view/atrium-layout.json').read_text())
MAP=LAYOUT['map']
MATS={
 'AT_STONE':'LAB_CONCRETE','AT_STEEL':'LAB_METAL','AT_PAINT':'LAB_PAINT',
 'AT_BRASS':'LAB_SIGNAL','AT_FLOOR':'LAB_METAL','AT_RAIL':'LAB_METAL',
 'AT_GLASS':'LAB_GLASS','AT_FABRIC':'LAB_CLOTH','AT_LIGHT':'LAB_SIGNAL',
}
def brush(x,z,y,mat):
    return box(point(x[0],z[1],y[0]),point(x[1],z[0],y[1]),mat)
def prism(poly,z0,z1,mat):
    # Convex cross section in x/y plane. Construct consistently inward
    # planes just like build_map.box; GoldSrc coordinate z becomes y.
    count=len(poly);v=[point(x,z,y) for z in (z0,z1) for x,y in poly]
    center=[sum(a[i] for a in v)/len(v) for i in range(3)]
    faces=[list(range(count)),list(range(count,2*count))]
    faces += [[i,(i+1)%count,(i+1)%count+count,i+count] for i in range(count)]
    result=[]
    for face in faces:
        a,b,c=[v[k] for k in face[:3]];u=[b[i]-a[i] for i in range(3)];w=[c[i]-a[i] for i in range(3)]
        normal=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]
        if sum(normal[i]*(center[i]-a[i]) for i in range(3))<0:b,c=c,b
        result.append(' '.join('( %d %d %d )'%p for p in (a,b,c))+' '+mat+' 0 0 0 1 1')
    return '{\n'+'\n'.join(result)+'\n}'
def arch(z,inner,thickness,depth,mat):
    # Gothic pointed profile: segmented planar brush arch, not a flat decal.
    outer=[]
    for i,(x,y) in enumerate(inner):
        a=inner[max(0,i-1)];b=inner[min(len(inner)-1,i+1)]
        dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
        outer.append((x-dy/l*thickness,y+dx/l*thickness))
    return [prism([inner[i],inner[i+1],outer[i+1],outer[i]],z-depth/2,z+depth/2,mat) for i in range(len(inner)-1)]
def generate(out):
    out.mkdir(parents=True,exist_ok=True);textures=out/'atrium-materials';textures.mkdir(exist_ok=True)
    chunks=[];entries=[];manifest=[];pos=12
    for name,source in MATS.items():
        diffuse,normal,height=authored(name,source)
        diffuse.save(textures/(name+'.tga'),compression='tga_rle');normal.save(textures/(name+'_normal.tga'),compression='tga_rle')
        if name=='AT_LIGHT':
            from PIL import Image, ImageDraw
            emissive=Image.new('RGB',(512,512),(234,160,74))
            d=ImageDraw.Draw(emissive)
            for q in range(0,512,128):d.rectangle((0,q,511,q+7),fill=(15,13,10))
            diffuse=emissive.copy();diffuse.save(textures/(name+'.tga'),compression='tga_rle')
            emissive.save(textures/(name+'_luma.tga'),compression='tga_rle')
        files=[textures/(name+'.tga'),textures/(name+'_normal.tga')]
        if name=='AT_LIGHT':files.append(textures/(name+'_luma.tga'))
        manifest.append({'id':name,'template':source,'resolution':diffuse.width,'tile_meters':128/36,
                         'normal':'tangent-space RGB, approximate height-derived',
                         'base_colorspace':'sRGB','normal_colorspace':'linear',
                         'files':[{'name':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size} for f in files]})
        data=miptex(name,diffuse);chunks.append(data);entries.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    (textures/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    (out/'atrium.wad').write_bytes(pack('<4sii',b'WAD3',len(entries),pos)+b''.join(chunks)+b''.join(entries))
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "atrium.wad"','"message" "ATRIUM VII - PRODUCTION BLOCKOUT"']
    def B(xs,zs,ys,mat='AT_STONE'):world.append(brush(xs,zs,ys,mat))
    # Exterior shell and base slab.
    B([-19,19],[-29,29],[-1,0],'AT_FLOOR');B([-19,19],[-29,29],[25,26],'AT_STEEL')
    for x in ([-19,-18],[18,19]):B(x,[-29,29],[0,25])
    for z in ([-29,-28],[28,29]):B([-18,18],z,[0,25])
    # Real playable floors (the void is intentionally open).
    for zone in LAYOUT['zones']:
        if zone['id'] in ('lower-cargo','checkpoint'):continue
        y=zone['level'];B(zone['x'],zone['z'],[y-.45,y],'AT_FLOOR')
    # First staged cabin, at its completed arrival position. Full moving
    # freight elevator animation lives on the next cinematic task.
    B([-12.6,-12.2],[20,25],[4.5,8.3],'AT_STEEL')
    B([-7.8,-7.4],[20,25],[4.5,8.3],'AT_STEEL')
    B([-12.6,-7.4],[24.6,25],[4.5,8.3],'AT_PAINT')
    B([-12.6,-7.4],[20,25],[8.0,8.3],'AT_STEEL')
    # entry porch, two guard/checkpoint queues, low railing separates flow.
    B([-18,-4],[20,26],[4.5,4.52],'AT_FLOOR')
    B([-13.5,-12.9],[-1.8,3.5],[4.5,7.7],'AT_STEEL');B([-7.5,-6.9],[-1.8,3.5],[4.5,7.7],'AT_STEEL')
    B([-13.5,-6.9],[-1.8,3.5],[7.6,7.95],'AT_PAINT')
    B([-12.9,-11],[-1.8,-.8],[4.5,5.6],'AT_BRASS');B([-9,-7.5],[-1.8,-.8],[4.5,5.6],'AT_BRASS')
    B([-9.3,-8.5],[4.8,5.15],[4.5,5.45],'AT_STEEL');B([-9.3,-8.5],[4.8,5.15],[5.45,5.65],'AT_LIGHT')
    for x in (-12.4,-7.8):B([x,x+.10],[4.1,14.5],[4.5,5.45],'AT_RAIL')
    # Story gate and frame: native solid brush, opened only by the local
    # server adapter after the RPG domain's permit event (no touch/use shortcut).
    B([-18,-12],[-3.2,-2.8],[4.5,7.8],'AT_STONE')
    B([-8,-4],[-3.2,-2.8],[4.5,7.8],'AT_STONE')
    B([-12,-8],[-3.2,-2.8],[7.3,8.2],'AT_STEEL')
    # Real safe rails with openings at crossing and staircase.
    def rail(x0,x1,z0,z1,y):
        B([x0,x1],[z0,z1],[y,y+.11],'AT_STEEL');B([x0,x1],[z0,z1],[y+.98,y+1.1],'AT_RAIL')
        if x1-x0>z1-z0:
            for i in range(int((x1-x0)/1.8)+1):
                x=min(x1-.11,x0+i*1.8);B([x,x+.11],[z0,z1],[y+.11,y+.98],'AT_RAIL')
        else:
            for i in range(int((z1-z0)/1.8)+1):
                z=min(z1-.11,z0+i*1.8);B([x0,x1],[z,z+.11],[y+.11,y+.98],'AT_RAIL')
    rail(-4.16,-4, -20,7,4.5);rail(-4.16,-4,11,26,4.5)
    rail(-4,10,6.86,7,4.5);rail(-4,10,11,11.14,4.5)
    rail(9.86,10,-8,7,4.5);rail(9.86,10,11,18,4.5)
    rail(9.86,10,-22,-16,7.5);rail(9.86,10,-12,-2,7.5)
    rail(-15,10,-16.14,-16,7.5);rail(-15,10,-12,-11.86,7.5)
    # Stairs supporting native movement; actual solid steps.
    s=LAYOUT['stair']
    for i in range(s['steps']):
        za=s['zStart']+(s['zEnd']-s['zStart'])*i/s['steps'];zb=s['zStart']+(s['zEnd']-s['zStart'])*(i+1)/s['steps']
        B(s['x'],[zb,za],[s['base'],s['base']+s['rise']*(i+1)/s['steps']],'AT_STEEL')
    # Monumental Gothic structural kit: deep buttresses, engaged pillars,
    # pointed arch ribs in the central volume. Everything is actual geometry.
    profile=[(-14,9),(-13.8,13),(-12.7,17),(-10,20.2),(-6,22.3),(0,24), (6,22.3),(10,20.2),(12.7,17),(13.8,13),(14,9)]
    for z in (-23,-9,5,19):
        for side in (-1,1):
            x=side*15
            B([x-1.45,x+1.45],[z-1.5,z+1.5],[0,9])
            B([x-1.05,x+1.05],[z-.9,z+.9],[9,23])
            B([x-1.7,x+1.7],[z-1.7,z+1.7],[8.6,9.4],'AT_STEEL')
            B([x-.28,x+.28],[z-.30,z+.30],[9.4,24.7],'AT_BRASS')
        world.extend(arch(z,profile,.7,.9,'AT_STONE'))
    # A separate massive overhead transport gantry, unreachable in this slice.
    for z in (-18,0,16):
        B([-18,18],[z-.65,z+.65],[16,16.55],'AT_STEEL')
        B([-18,18],[z+.7,z+.84],[16.55,18.25],'AT_RAIL')
    for side in (-1,1):
        x=side*17.6
        for h in (2.6,9.5,13.5):
            B([x-.22,x+.22],[-27,27],[h,h+.35],'AT_STEEL')
    # Physical task-light fixtures at the same coordinates as the native
    # warm dynamic sources. Outer casing and luma center are separate brushes.
    for side,z in ((-1,19),(-1,4),(-1,-9),(1,9)):
        x=side*16.5
        B([x+side*.30-.10,x+side*.30+.10],[z-.36,z+.36],[6.2,7.28],'AT_STEEL')
        B([x-.30,x+.30],[z-.27,z+.27],[6.32,7.16],'AT_LIGHT')
        face=x-side*.41
        B([face-.045,face+.045],[z-.35,z+.35],[6.25,6.33],'AT_RAIL')
        B([face-.045,face+.045],[z-.35,z+.35],[7.17,7.25],'AT_RAIL')
        for offset in (-.22,0,.22):B([face-.045,face+.045],[z+offset-.025,z+offset+.025],[6.33,7.17],'AT_RAIL')
    # Upper/lower cargo masses make the vertical scale readable.
    for x,z in [(-5,-18),(1,-21),(9,14),(4,1)]:
        for dx in (-1.4,1.4):B([x+dx-1.1,x+dx+1.1],[z-1,z+1],[0,2.1],'AT_PAINT')
    world.append('}')
    world+=['{','"classname" "func_door"','"targetname" "hive_arrival_exit"','"angle" "-1"','"speed" "96"','"wait" "-1"','"lip" "0"',brush([-12,-8],[-3.2,-2.8],[4.5,7.3],'AT_STEEL'),'}']
    x,y,z=LAYOUT['spawn'];world.append(entity('info_player_start',origin=' '.join(map(str,point(x,z,y))),angle=90))
    # Mixed warm human-scale light and cold upper ambient.
    for x,z,y,col,power in [(-10,19,8,'242 171 94',450),(-10,4,8,'238 172 99',500),(-10,-9,10,'210 145 80',400),(12,9,9,'200 152 91',400),(14,-9,12,'204 161 100',340),(0,-14,16,'173 202 219',520),(0,7,19,'143 174 201',650),(-3,-23,21,'144 171 204',650),(2,0,5,'126 152 162',250),(-8,-16,3,'225 153 76',380),(5,17,3,'219 160 94',350),(-6,15,14,'160 181 192',470)]:
        world.append(entity('light',origin=' '.join(map(str,point(x,z,y))),_light=col+' '+str(power)))
    (out/(MAP+'.map')).write_text('\n'.join(world)+'\n',encoding='ascii')
    (out/'atrium-layout.json').write_text(json.dumps(LAYOUT,indent=2),encoding='utf8')
def compile_map(out,tools):
    for tool,args in [('hlcsg',['-wadinclude','atrium.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:
        subprocess.run([str((tools/tool).resolve()),*args,MAP+'.map'],cwd=out,check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=ROOT/'.build/atrium');ap.add_argument('--tools',type=Path);args=ap.parse_args()
    generate(args.output)
    if args.tools:compile_map(args.output,args.tools)

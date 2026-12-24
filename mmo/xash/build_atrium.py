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
 'AT_COOL':'LAB_GLASS',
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
    subprocess.run(['node',str(ROOT/'validate_zone.mjs'),str(ROOT/'view/atrium-layout.json')],check=True)
    out.mkdir(parents=True,exist_ok=True);textures=out/'atrium-materials';textures.mkdir(exist_ok=True)
    chunks=[];entries=[];manifest=[];pos=12
    for name,source in MATS.items():
        diffuse,normal,height=authored(name,source)
        diffuse.save(textures/(name+'.tga'),compression='tga_rle');normal.save(textures/(name+'_normal.tga'),compression='tga_rle')
        if name in ('AT_LIGHT','AT_COOL'):
            from PIL import Image, ImageDraw
            emissive=Image.new('RGB',(512,512),(234,160,74) if name=='AT_LIGHT' else (122,184,212))
            d=ImageDraw.Draw(emissive)
            for q in range(0,512,128):d.rectangle((0,q,511,q+7),fill=(15,13,10))
            diffuse=emissive.copy();diffuse.save(textures/(name+'.tga'),compression='tga_rle')
            emissive.save(textures/(name+'_luma.tga'),compression='tga_rle')
        files=[textures/(name+'.tga'),textures/(name+'_normal.tga')]
        if name in ('AT_LIGHT','AT_COOL'):files.append(textures/(name+'_luma.tga'))
        manifest.append({'id':name,'template':source,'resolution':diffuse.width,'tile_meters':128/36,
                         'normal':'tangent-space RGB, approximate height-derived',
                         'base_colorspace':'sRGB','normal_colorspace':'linear',
                         'files':[{'name':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size} for f in files]})
        data=miptex(name,diffuse);chunks.append(data);entries.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    (textures/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    (out/'atrium.wad').write_bytes(pack('<4sii',b'WAD3',len(entries),pos)+b''.join(chunks)+b''.join(entries))
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "atrium.wad"','"message" "ATRIUM VII - PRODUCTION ART PASS"']
    def B(xs,zs,ys,mat='AT_STONE'):world.append(brush(xs,zs,ys,mat))
    # Exterior shell and base slab.
    B([-19,19],[-29,29],[-1,0],'AT_FLOOR');B([-19,19],[-29,29],[25,26],'AT_STEEL')
    for x in ([-19,-18],[18,19]):B(x,[-29,29],[0,25])
    for z in ([-29,-28],[28,29]):B([-18,18],z,[0,25])
    # Real playable floors (the void is intentionally open).
    for zone in LAYOUT['zones']:
        if zone['id'] in ('lower-cargo','checkpoint'):continue
        y=zone['level'];B(zone['x'],zone['z'],[y-.45,y],'AT_FLOOR')
    # Cabin starts 4.5m above the docking position. It is an actual
    # native moving BSP submodel (MOVETYPE_PUSH func_door), not a world
    # brush or UI interpolation. Landing remains solid underneath it;
    # the player spawns outside the motion envelope at z=19.
    lift=LAYOUT['lift'];x0,x1=lift['x'];z0,z1=lift['z'];base=lift['startFloor'];top=base+lift['height']
    cabin=[
        brush([x0,x1],[z0,z1],[base,base+lift['floorThickness']],'AT_FLOOR'),
        brush([x0,x0+.4],[z0,z1],[base,top],'AT_STEEL'),
        brush([x1-.4,x1],[z0,z1],[base,top],'AT_STEEL'),
        brush([x0,x1],[z1-.4,z1],[base,top],'AT_PAINT'),
        brush([x0,x1],[z0,z1],[top-.3,top],'AT_STEEL'),
        brush([x0+.5,x1-.5],[z1-.47,z1-.4],[base+2.55,base+2.85],'AT_LIGHT'),
    ]
    # Frame & guide rails are structural world geometry outside the cabin
    # envelope, making travel visible whilst the player stands at the dock.
    for x in (x0-.42,x1+.42):
        B([x-.12,x+.12],[z0,z0+.22],[4.5,top+.4],'AT_RAIL')
        B([x-.18,x+.18],[z0-.20,z0],[4.5,5.25],'AT_BRASS')
    B([x0-.5,x1+.5],[z0-.20,z0],[top+.4,top+.75],'AT_STEEL')
    # entry porch, two guard/checkpoint queues, low railing separates flow.
    B([-18,-4],[20,26],[4.5,4.52],'AT_FLOOR')
    B([-13.5,-12.9],[-1.8,3.5],[4.5,7.7],'AT_STEEL');B([-7.5,-6.9],[-1.8,3.5],[4.5,7.7],'AT_STEEL')
    B([-13.5,-6.9],[-1.8,3.5],[7.6,7.95],'AT_PAINT')
    B([-12.9,-11],[-1.8,-.8],[4.5,5.6],'AT_BRASS');B([-9,-7.5],[-1.8,-.8],[4.5,5.6],'AT_BRASS')
    B([-9.3,-8.5],[4.8,5.15],[4.5,5.45],'AT_STEEL');B([-9.3,-8.5],[4.8,5.15],[5.45,5.65],'AT_LIGHT')
    B([-12.4,-12.3],[4.1,14.5],[4.5,5.45],'AT_RAIL')
    # A signed service bypass beside the queue leads directly to the
    # crossing. Native 2.6m clear opening, not an invisible trigger.
    opening=LAYOUT['route']['queueOpening'][2]
    B([-7.8,-7.7],[4.1,opening-1.3],[4.5,5.45],'AT_RAIL')
    B([-7.8,-7.7],[opening+1.3,14.5],[4.5,5.45],'AT_RAIL')
    for z in (opening-1.45,opening+1.45):
        B([-7.85,-7.60],[z-.12,z+.12],[4.5,7.45],'AT_STEEL')
    B([-7.85,-7.55],[opening-1.50,opening+1.50],[6.88,7.35],'AT_STEEL')
    B([-8.15,-7.35],[opening-.48,opening+.48],[4.5,4.52],'AT_BRASS')
    # Visible solid foundation for the native hero MDL. Covers the
    # cabinet footprint; not an empty non-colliding visual prop.
    foundation=LAYOUT['heroProps']['archive']['foundation']
    B(foundation['x'],foundation['z'],foundation['y'],'AT_STEEL')
    ration=LAYOUT['heroProps']['ration']['foundation']
    B(ration['x'],ration['z'],ration['y'],'AT_STEEL')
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
    detail_start=len(world)
    # Production architecture pass: layered metal ribs, deep shaft wall
    # tracery, practical lamps and recognisable checkpoint signage. Detail
    # stays outside the verified walk/trace corridor (x -12.4..-7.8).
    # Far end: monumental recesses with cool industrial glazing, ornamental
    # pointed steel ribs and vertical mullions. Actual emissive luma surfaces.
    for x in (-10,0,10):
        B([x-3.1,x+3.1],[-28,-27.65],[8.3,20.8],'AT_STEEL')
        B([x-2.7,x+2.7],[-27.65,-27.55],[9,17.1],'AT_COOL')
        B([x-2.7,x+2.7],[-27.50,-27.30],[8.65,9.12],'AT_BRASS')
        B([x-2.7,x+2.7],[-27.50,-27.30],[16.95,17.35],'AT_STEEL')
        for dx in (-2.6,-1.3,0,1.3,2.6):
            B([x+dx-.09,x+dx+.09],[-27.55,-27.25],[9,17.4],'AT_RAIL')
        for h in (11,13,15):
            B([x-2.7,x+2.7],[-27.55,-27.22],[h,h+.12],'AT_RAIL')
        crown=[(x-2.8,17),(x-2.1,18.3),(x,20.3),(x+2.1,18.3),(x+2.8,17)]
        world.extend(arch(-27.37,crown,.24,.42,'AT_BRASS'))
    # Layered engaged pilasters, service bands and inset vertical lights.
    for z in (-23,-9,5,19):
        for side in (-1,1):
            x=side*15
            # Above both playable floors: rolled-metal inner ribs and collars.
            ib=x-side*1.12
            B([ib-.17,ib+.17],[z-.52,z+.52],[9.55,20.8],'AT_STEEL')
            B([ib-.20,ib+.20],[z-.22,z+.22],[10.4,13.4],'AT_BRASS')
            for h in (10,14.4,18.4):
                B([x-1.22,x+1.22],[z-1.08,z+1.08],[h,h+.20],'AT_STEEL')
            B([ib-side*.24-.10,ib-side*.24+.10],[z-.20,z+.20],[15,17.65],'AT_COOL')
        # Finer raised metal edge following the original masonry ribs.
        world.extend(arch(z+.63,profile,.24,.31,'AT_STEEL'))
    # Gantry side lattice and suspended maintenance lights. Clearance is
    # >8m over the main landing, no new obstruction of stair or bridge.
    for z in (-18,0,16):
        for x in range(-16,17,4):
            B([x-.10,x+.10],[z-.65,z+.84],[16.3,18.10],'AT_STEEL')
            B([x-.85,x+.85],[z-.55,z+.55],[15.78,16.01],'AT_STEEL')
            B([x-.65,x+.65],[z-.39,z+.39],[15.66,15.78],'AT_COOL')
        B([-18,18],[z-.76,z-.63],[17.95,18.12],'AT_BRASS')
    # Human scale: reinforced booth fascia, amber counter lamps, practical
    # duty signage VII made from relief metal, not a screen-space overlay.
    B([-13.52,-6.88],[3.48,3.83],[7.58,8.35],'AT_STEEL')
    B([-13.46,-6.94],[3.83,3.91],[7.64,8.26],'AT_PAINT')
    B([-12.9,-7.55],[3.91,4.01],[7.65,7.77],'AT_BRASS')
    B([-12.9,-7.55],[3.91,4.01],[8.12,8.22],'AT_BRASS')
    # Roman numeral in warm luma; segmented diagonal strokes form the V.
    def glyph(poly):world.append(prism(poly,4.01,4.11,'AT_LIGHT'))
    glyph([(-10.95,8.07),(-10.84,8.07),(-10.63,7.81),(-10.72,7.81)])
    glyph([(-10.63,7.81),(-10.54,7.81),(-10.35,8.07),(-10.46,8.07)])
    for gx in (-10.21,-9.98):
        B([gx,gx+.085],[4.01,4.11],[7.81,8.07],'AT_LIGHT')
    for x in (-12.6,-7.4):
        B([x-.22,x+.22],[3.90,4.16],[7.0,7.48],'AT_STEEL')
        B([x-.14,x+.14],[4.16,4.23],[7.06,7.42],'AT_LIGHT')
        # Queue approach: separate, wall-hugging upright stanchions with
        # hand-height visual indicator, no extra collision in the pathway.
    for z in (5.0,9.5,14.0):
        for x in (-12.55,-7.67):
            if x==-7.67 and z==9.5:continue
            B([x-.095,x+.095],[z-.12,z+.12],[4.5,5.55],'AT_STEEL')
            B([x-.12,x+.12],[z-.15,z+.15],[5.49,5.63],'AT_BRASS')
    # Portal after registration: layered frame and warm threshold lighting.
    for x in (-12.22,-7.78):
        B([x-.18,x+.18],[-2.65,-2.53],[4.5,7.8],'AT_STEEL')
        B([x-.10,x+.10],[-2.53,-2.43],[5.5,6.9],'AT_LIGHT')
    B([-12.25,-7.75],[-2.74,-2.48],[7.8,8.1],'AT_BRASS')
    # Lower cargo servicing: grooved casing, stacked secondary crates,
    # loading marker lights, ceiling hangars; viewable from upper rails.
    for x,z in ((-5,-18),(1,-21),(9,14),(4,1)):
        for dx in (-1.4,1.4):
            B([x+dx-1.1,x+dx+1.1],[z-.94,z+.94],[2.10,2.25],'AT_STEEL')
            for edge in (-1.0,1.0):
                B([x+dx+edge-.09,x+dx+edge+.09],[z-1.06,z+1.06],[.06,2.19],'AT_RAIL')
    # Real exhaust fixtures at the exact native plume emitters. Place
    # bodies outside all published walk/interaction corridors.
    for vent in LAYOUT['atmosphere']['ventEmitters']:
        x,top,z=vent['origin'];floor=vent['floor']
        B([x-.60,x+.60],[z-.52,z+.52],[floor,top-.24],'AT_STEEL')
        B([x-.70,x+.70],[z-.61,z+.61],[floor+.08,floor+.21],'AT_BRASS')
        B([x-.69,x+.69],[z-.61,z+.61],[top-.25,top-.13],'AT_STEEL')
        B([x-.56,x+.56],[z-.46,z+.46],[top-.13,top-.08],'AT_PAINT')
        for dx in (-.43,-.21,0,.21,.43):
            B([x+dx-.034,x+dx+.034],[z-.46,z+.46],[top-.08,top+.015],'AT_RAIL')
        # Small maintenance indicator and flange are recognizable at eye height.
        B([x-.36,x+.36],[z+.51,z+.57],[floor+.30,floor+.45],'AT_COOL')
    details=world[detail_start:];del world[detail_start:]
    # Upper/lower cargo masses make the vertical scale readable.
    for x,z in [(-5,-18),(1,-21),(9,14),(4,1)]:
        for dx in (-1.4,1.4):B([x+dx-1.1,x+dx+1.1],[z-1,z+1],[0,2.1],'AT_PAINT')
    world.append('}')
    # VHLT detail brushes are merged into the world hull and lightmapped,
    # but do not split structural VIS portals. Keep their physical collision.
    world+=['{','"classname" "func_detail"','"zhlt_detaillevel" "1"',*details,'}']
    # Downward travel == (height - lip), HLSDK subtracts 2-unit
    # bbox expansion. No touch activation; server adapter owns start.
    world+=['{','"classname" "func_door"','"targetname" "'+lift['target']+'"','"angle" "-2"',
            '"speed" "'+str(lift['speed'])+'"','"wait" "-1"','"lip" "0"','"spawnflags" "256"',*cabin,'}']
    world+=['{','"classname" "func_door"','"targetname" "hive_arrival_exit"','"angle" "-1"','"speed" "96"','"wait" "-1"','"lip" "0"',brush([-12,-8],[-3.2,-2.8],[4.5,7.3],'AT_STEEL'),'}']
    x,y,z=LAYOUT['spawn'];world.append(entity('info_player_start',origin=' '.join(map(str,point(x,z,y))),angle=90))
    # Mixed warm human-scale light and cold upper ambient.
    for x,z,y,col,power in [(-7.0,9,6.7,'255 193 111',230),(14.0,-6.1,10.0,'144 215 204',360),(-10,18,8,'255 184 99',700),(-10,4.7,7.35,'255 184 92',520),(-12.2,2.7,6.85,'255 189 117',290),(-7.8,2.7,6.85,'243 163 75',280),(-10,-9,10,'210 145 80',400),(12,9,9,'200 152 91',400),(14,-9,12,'204 161 100',340),(0,-14,15.4,'143 192 226',900),(-10,-25.5,15,'108 173 229',850),(0,-25.5,15,'110 172 225',900),(10,-25.5,15,'108 173 229',850),(0,7,19,'143 174 201',650),(-3,-23,21,'144 171 204',650),(2,0,5,'126 152 162',250),(-8,-16,3,'225 153 76',380),(5,17,3,'219 160 94',350),(-6,15,14,'160 181 192',470)]:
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

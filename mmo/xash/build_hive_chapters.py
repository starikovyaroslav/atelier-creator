"""Compile the three remaining original Hive chapter spaces from their contracts.
Each has a distinct architectural plan, actual solid props, local light sources and
physical passage between native interaction anchors. No borrowed game data.
"""
import argparse,json,subprocess
from pathlib import Path
from build_tithe import brush,ROOT,generate as generate_tithe
from build_map import entity,point
from build_atrium import arch

def build(zone,out,materials,tools):
    # Reuse the verified original material WAD writer and no imported map.
    generate_tithe(out,materials)
    (out/'hive_tithe.map').unlink()
    lp=ROOT/'view'/f'{zone}-layout.json'
    subprocess.run(['node',str(ROOT/'validate_zone.mjs'),str(lp)],check=True)
    l=json.loads(lp.read_text());world=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "tithe.wad"',f'"message" "HIVE - {zone.upper()}"']
    def B(x,z,y,mat='AT_STONE'):world.append(brush(x,z,y,mat))
    x0,x1=l['bounds']['x'];z0,z1=l['bounds']['z'];h=l['bounds']['y'][1]
    B([x0-1,x1+1],[z0-1,z1+1],[-1,0],'AT_FLOOR');B([x0-1,x1+1],[z0-1,z1+1],[h,h+1],'AT_STEEL')
    for x in ([x0-1,x0],[x1,x1+1]):B(x,[z0-1,z1+1],[0,h])
    for z in ([z0-1,z0],[z1,z1+1]):B([x0,x1],z,[0,h])
    lights=[]
    def light(x,z,y,colour,power):lights.append(entity('light',origin=' '.join(map(str,point(x,z,y))),_light=f'{colour} {power}'))
    def strip(x,z,y,mat):B(x,z,y,mat)
    if zone=='vox':
        # Tall transmission stacks on either side, central aisle and actual
        # elevated relay platform. Wide southern floor, side repair alcoves.
        for x in (-6,6):
            for z in (12,4,-4):
                B([x-1.2,x+1.2],[z-1.5,z+1.5],[0,8.5],'AT_STEEL')
                B([x-1.3,x+1.3],[z-1.6,z+1.6],[8.4,8.7],'AT_BRASS')
                for y in (1.5,3.5,5.5,7.5):strip([x-1.24,x+1.24],[z-1.53,z-1.45],[y,y+.18],'AT_COOL')
                B([x-.5,x+.5],[z-.5,z+.5],[8.7,12.8],'AT_RAIL')
                light(x,z+2.2,3.6,'112 204 239',270)
        B([-18,18],[-22,-12],[2.65,3],'AT_STEEL')
        s=l['stair']
        for i in range(s['steps']):
            za=s['zStart']+(s['zEnd']-s['zStart'])*i/s['steps'];zb=s['zStart']+(s['zEnd']-s['zStart'])*(i+1)/s['steps']
            B(s['x'],[zb,za],[0,s['rise']*(i+1)/s['steps']],'AT_STEEL')
        for x in ([-18,-2],[2,18]):B(x,[-12.2,-12],[3,4.1],'AT_RAIL')
        # ground-level east bypass under the platform ends at freight.
        for z in (17,-1,-17):light(0,z,7,'103 173 212',600)
        light(-12,-5,3.2,'255 175 104',370);light(12,9,4,'242 173 93',300);light(0,-18,6,'116 229 215',500);light(16,-18,1.9,'245 164 91',240)
        B([-1.4,1.4],[-22,-21.3],[3,12],'AT_STEEL');B([-.25,.25],[-21.4,-20.9],[7,10.5],'AT_COOL')
    elif zone=='verdict':
        # Ceremonial hall, central vaulted audience nave and opposing
        # authority/resident galleries with staggered pew-like seating.
        for z in (-17,-7,3,14):
            for x in (-8,8):
                B([x-.7,x+.7],[z-.7,z+.7],[0,11.5],'AT_STONE')
                B([x-.92,x+.92],[z-.92,z+.92],[0,.35],'AT_BRASS')
            world.extend(arch(z,[(-7.1,8),(-6.0,11),(-3.7,13.5),(0,15),(3.7,13.5),(6.0,11),(7.1,8)],.65,.62,'AT_BRASS'))
            light(0,z,10,'250 196 122',720)
        for x in (-15,15):
            for z in (6,10,14):
                B([x-2,x+2],[z-.5,z+.5],[0,.55],'AT_STEEL')
                B([x-2,x+2],[z+.32,z+.52],[.55,1.1],'AT_BRASS')
        for x in (-13,13):light(x,1,4,'187 208 207',550)
        B([-5,5],[-23,-22.5],[0,9],'AT_STEEL');B([-.15,.15],[-22.6,-22.35],[4,8],'AT_LIGHT')
    elif zone=='epilogue':
        # Broad residential market square, lower canopies and windowed
        # tenements framing a north observation vista. No copy of nave.
        for x in (-18,18):
            for z in (-15,-5,5,15):
                B([x-2.8,x+2.8],[z-3.1,z+3.1],[0,8],'AT_STONE')
                B([x-3,x+3],[z-3.3,z+3.3],[8,8.5],'AT_STEEL')
                inner=x+2.83 if x<0 else x-2.83
                for zz in (-1.6,1.6):
                    B([inner-.08,inner+.08],[z+zz-.6,z+zz+.6],[3.6,5.4],'AT_LIGHT')
                light(x+(4 if x<0 else -4),z,3.8,'245 173 103',220)
        for x in (-8,8):
            B([x-.3,x+.3],[-10,-9.4],[0,3.6],'AT_RAIL')
            B([x-3,x+3],[-12,-7],[3.4,3.7],'AT_BRASS')
        for z in (18,8,-4,-17):light(0,z,8,'161 205 224',700)
        # View across a sealed local architectural vista, not an open leak.
        B([-16,16],[-23.7,-23.2],[0,2.2],'AT_BRASS')
        B([-16,16],[-23.5,-23.15],[2.2,12],'AT_COOL')
        for x in (-14,-7,0,7,14):B([x-.35,x+.35],[-23.25,-22.9],[2.2,12],'AT_STEEL')
    for key,p in l['heroProps'].items():
        f=p['foundation'];B(f['x'],f['z'],f['y'],'AT_STEEL')
        B(f['x'],f['z'],[f['y'][1],f['y'][1]+.06],'AT_BRASS')
        x=(f['x'][0]+f['x'][1])/2;z=f['z'][1]
        B([x-.35,x+.35],[z-.06,z+.025],[f['y'][1]-.38,f['y'][1]-.12],'AT_COOL')
        light(x,z+.85,f['y'][1]+1.7,'199 226 191',240)
    world.append('}')
    x,y,z=l['spawn'];world.append(entity('info_player_start',origin=' '.join(map(str,point(x,z,y))),angle=90));world+=lights
    name=l['map'];(out/(name+'.map')).write_text('\n'.join(world)+'\n',encoding='ascii')
    if tools:
        for tool,args in [('hlcsg',['-wadinclude','tithe.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:
            subprocess.run([str((tools/tool).resolve()),*args,name+'.map'],cwd=out,check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--materials',type=Path,required=True);ap.add_argument('--tools',type=Path);args=ap.parse_args()
    for z in ['vox','verdict','epilogue']:build(z,args.output/z,args.materials,args.tools)

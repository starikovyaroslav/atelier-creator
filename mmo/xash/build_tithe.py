"""Original native warehouse graybox from one layout contract.
The existing authored Atrium material set is reused, not game data.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
from struct import pack
from PIL import Image
from build_map import box,entity,point
from build_material_lab import miptex
from build_atrium import arch

ROOT=Path(__file__).resolve().parent
LAYOUT=ROOT/'view/tithe-layout.json'
MATS=('AT_STONE','AT_STEEL','AT_FLOOR','AT_PAINT','AT_BRASS','AT_LIGHT','AT_COOL','AT_RAIL')
def brush(x,z,y,mat):
    return box(point(x[0],z[1],y[0]),point(x[1],z[0],y[1]),mat)
def generate(out,materials,atmosphere=False):
    if atmosphere:import tithe_atmosphere,tithe_witness_facade,tithe_crane_landmark
    subprocess.run(['node',str(ROOT/'validate_zone.mjs'),str(LAYOUT)],check=True)
    l=json.loads(LAYOUT.read_text());out.mkdir(parents=True,exist_ok=True)
    declared=json.loads((materials/'manifest.json').read_text())
    hashes={f['name']:f['sha256'] for entry in declared for f in entry['files']}
    chunks=[];entries=[];pos=12
    for name in MATS:
        file=materials/(name+'.tga')
        if hashlib.sha256(file.read_bytes()).hexdigest()!=hashes[file.name]:raise ValueError('Unverified material '+name)
        data=miptex(name,Image.open(file).convert('RGB'));chunks.append(data)
        entries.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    if atmosphere:
        for name,im in tithe_atmosphere.materials(materials).items():
            data=miptex(name,im);chunks.append(data);entries.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    if atmosphere:
        for name,im in tithe_witness_facade.materials(materials).items():
            data=tithe_witness_facade.miptex(name,im);chunks.append(data);entries.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    if atmosphere:
        for name,im in tithe_crane_landmark.materials(materials).items():
            data=tithe_crane_landmark.miptex(name,im);chunks.append(data);entries.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    (out/'tithe.wad').write_bytes(pack('<4sii',b'WAD3',len(entries),pos)+b''.join(chunks)+b''.join(entries))
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "tithe.wad"','"message" "HIVE - TITHE WAREHOUSE"']
    def B(x,z,y,mat='AT_STONE'):
        if atmosphere:mat=tithe_atmosphere.shell_material(x,z,y,mat)
        world.append(brush(x,z,y,mat))
    # Sealed warehouse shell, two bays open to a long central nave.
    B([-19,19],[-25,25],[-1,0],'AT_FLOOR');B([-19,19],[-25,25],[14,15],'AT_STEEL')
    for x in ([-19,-18],[18,19]):B(x,[-25,25],[0,14])
    for z in ([-25,-24],[24,25]):B([-18,18],z,[0,14])
    for z in (-16,-5,6,17):
        for x in (-6.2,6.2):
            B([x-.65,x+.65],[z-.6,z+.6],[0,11],'AT_STONE')
            B([x-.82,x+.82],[z-.82,z+.82],[0,.45],'AT_BRASS')
        # Overhead nave ribs and brass ribs on pillar caps, leave 10m passage.
        B([-7.1,-5.3],[z-.82,z+.82],[10.2,11.2],'AT_BRASS')
        B([5.3,7.1],[z-.82,z+.82],[10.2,11.2],'AT_BRASS')
        B([-6.2,6.2],[z-.45,z+.45],[12.3,13.4],'AT_STEEL')
        world.extend(arch(z,[(-5.2,7.5),(-4.8,9.8),(-3.1,11.1),(0,12.5),(3.1,11.1),(4.8,9.8),(5.2,7.5)],.6,.55,'TT_BRONZE' if atmosphere else 'AT_BRASS'))
    # Upper supervision catwalk and real stairs.
    deck=next(z for z in l['zones'] if z['id']=='supervision-deck')
    B(deck['x'],deck['z'],[2.6,3],'AT_FLOOR')
    s=l['stair']
    for i in range(s['steps']):
        za=s['zStart']+(s['zEnd']-s['zStart'])*i/s['steps'];zb=s['zStart']+(s['zEnd']-s['zStart'])*(i+1)/s['steps']
        B(s['x'],[zb,za],[0,s['rise']*(i+1)/s['steps']],'AT_STEEL')
    B([10,10.18],[-23,-10],[3,4.05],'AT_RAIL')
    B([10,18],[-23,-22.82],[3,4.05],'AT_RAIL')
    B([10,13],[-10.18,-10],[3,4.05],'AT_RAIL');B([15,18],[-10.18,-10],[3,4.05],'AT_RAIL')
    # Physically solid main crate and records table from hero anchors.
    for key,p in l['heroProps'].items():
        f=p['foundation'];B(f['x'],f['z'],f['y'],'AT_PAINT' if key!='ledger' else 'AT_STEEL')
        B(f['x'],f['z'],[f['y'][1],f['y'][1]+.08],'AT_BRASS')
        for x in (f['x'][0],f['x'][1]-.12):B([x,x+.12],f['z'],[0,f['y'][1]],'AT_STEEL')
    # Storage masses beyond the intended walkable paths; intentional
    # negative space in the nave, not a grid of identical boxes.
    for x,z in [(-15,-7),(-15,-10),(-11,-12),(16.65,-6),(15,7),(15,12)]:
        B([x-1.3,x+1.3],[z-1.2,z+1.2],[0,2.1],'AT_PAINT')
        B([x-1.35,x+1.35],[z-1.25,z+1.25],[2.06,2.15],'AT_STEEL')
    # Freight destination: real recessed architectural doorway, transition
    # interaction will be implemented by the campaign adapter (not a teleport).
    for x in ([-3.0,-2.2],[2.2,3.0]):B(x,[-23.0,-21.0],[0,5.4],'AT_BRASS')
    B([-3,3],[-23,-21],[5.0,5.4],'AT_BRASS')
    B([-2.2,2.2],[-23.0,-22.5],[0,5],'AT_STEEL')
    world.append('}')
    if atmosphere:
        detail=[];tithe_atmosphere.detail(detail);tithe_witness_facade.detail(detail);tithe_crane_landmark.detail(detail);world.extend(['{','"classname" "func_detail"','"zhlt_detaillevel" "1"','"zhlt_noclip" "1"',*detail,'}'])
    x,y,z=l['spawn'];world.append(entity('info_player_start',origin=' '.join(map(str,point(x,z,y))),angle=90))
    for x,z,y,c,p in (tithe_atmosphere.ambient_lights() if atmosphere else [(0,19,5,'245 190 117',480),(0,5,10,'230 172 105',750),(0,-8,10,'148 205 220',880),(-12,3,4,'255 184 100',320),(12,3,4,'255 184 100',320),(0,-11,5,'140 211 184',430),(0,-20,5,'245 175 93',600),(14,-18,7,'130 185 209',340)]):
        world.append(entity('light',origin=' '.join(map(str,point(x,z,y))),_light=f'{c} {p}'))
    if atmosphere:
        for i,(origin,target,color,power) in enumerate(tithe_atmosphere.spots()):
            name='tithe_spot_'+str(i);world.append(entity('info_target',targetname=name,origin=' '.join(map(str,point(*target)))))
            world.append(entity('light_spot',origin=' '.join(map(str,point(*origin))),target=name,_light=f'{color} {power}',_cone=28,_cone2=50))
    if atmosphere:
        for x,z,y,c,p in tithe_witness_facade.ambient_lights():
            world.append(entity('light',origin=' '.join(map(str,point(x,z,y))),_light=f'{c} {p}'))
        for i,(origin,target,color,power) in enumerate(tithe_witness_facade.spots()):
            name='tithe_witness_spot_'+str(i);world.append(entity('info_target',targetname=name,origin=' '.join(map(str,point(*target)))))
            world.append(entity('light_spot',origin=' '.join(map(str,point(*origin))),target=name,_light=f'{color} {power}',_cone=28,_cone2=50))
    if atmosphere:
        for i,(origin,target,color,power,cone,cone2) in enumerate(tithe_crane_landmark.spots()):
            name='tithe_crane_spot_'+str(i);world.append(entity('info_target',targetname=name,origin=' '.join(map(str,point(*target)))))
            world.append(entity('light_spot',origin=' '.join(map(str,point(*origin))),target=name,_light=f'{color} {power}',_cone=cone,_cone2=cone2))
    (out/'hive_tithe.map').write_text('\n'.join(world)+'\n',encoding='ascii')
    (out/'tithe-layout.json').write_text(json.dumps(l,indent=2,ensure_ascii=False)+'\n')
def compile_map(out,tools):
    for tool,args in [('hlcsg',['-wadinclude','tithe.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:
        subprocess.run([str((tools/tool).resolve()),*args,'hive_tithe.map'],cwd=out,check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--materials',type=Path,required=True);ap.add_argument('--tools',type=Path);ap.add_argument('--atmosphere',action='store_true');args=ap.parse_args()
    generate(args.output,args.materials,args.atmosphere)
    if args.tools:compile_map(args.output,args.tools)

"""Native Shift VII R1 greybox. No production story replacement, no external
assets: use the verified Atrium material palette as blockout orientation.
The lab-only gate button is physically used in the engine, not quest reward.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
from struct import pack
from PIL import Image
from build_map import entity,point
from build_atrium import brush,arch
from build_material_lab import miptex
ROOT=Path(__file__).resolve().parent
LAYOUT=ROOT/'view/shift-vii-layout.json'
MATS=('AT_STONE','AT_STEEL','AT_FLOOR','AT_PAINT','AT_BRASS','AT_LIGHT','AT_COOL','AT_RAIL')
def generate(out,materials,story=False):
    subprocess.run(['node',str(ROOT/'validate_zone.mjs'),str(LAYOUT)],check=True)
    l=json.loads(LAYOUT.read_text());map_name="hive_shift_vii_story" if story else l["map"];out.mkdir(parents=True,exist_ok=True)
    declared=json.loads((materials/'manifest.json').read_text());hashes={f['name']:f['sha256'] for entry in declared for f in entry['files']}
    chunks=[];entries=[];pos=12
    for name in MATS:
        p=materials/(name+'.tga');raw=p.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=hashes[p.name]:raise ValueError('Unverified material '+name)
        data=miptex(name,Image.open(p).convert('RGB'));chunks.append(data);entries.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    (out/'shift-vii.wad').write_bytes(pack('<4sii',b'WAD3',len(entries),pos)+b''.join(chunks)+b''.join(entries))
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "shift-vii.wad"','"message" "SHIFT VII - R1 GREYBOX LAB"']
    def B(x,z,y,mat='AT_STONE'):world.append(brush(x,z,y,mat))
    # Sealed space with one continuous ground floor; landmark arch and
    # side galleries at different heights. Real native hulls, no teleport.
    B([-19,19],[-29,29],[-1,0],'AT_FLOOR');B([-19,19],[-29,29],[16,17],'AT_STEEL')
    for x in ([-19,-18],[18,19]):B(x,[-29,29],[0,16])
    for z in ([-29,-28],[28,29]):B([-18,18],z,[0,16])
    # Entry porch frames the plaza; visual axes deliberately remain open.
    for x in ([-6.7,-5.7],[5.7,6.7]):B(x,[17,20],[0,6.2],'AT_STEEL')
    B([-6.7,6.7],[17,19],[5.6,6.3],'AT_BRASS')
    # Two physically different side paths, each has two readable openings.
    for x in ([-7.2,-6.8],[6.8,7.2]):
        for z in ([-8,-5.2],[-1.8,7.0],[11.0,24]):B(x,z,[0,6.4])
        for z in ([-5.2,-1.8],[7,11]):B(x,z,[5.6,6.4],'AT_BRASS')
    # Visible vaulted axes give a grand space while leaving clear circulation.
    for z in (-4.5,6.1,13.9):
        world.extend(arch(z,[(-6.3,6),(-5.4,9.2),(-2.8,12),(0,14.1),(2.8,12),(5.4,9.2),(6.3,6)],.45,.45,'AT_STEEL'))
    # Public archive upper deck and genuine steps, with safe railing.
    deck=l['zones'][4];B(deck['x'],deck['z'],[2.65,3],'AT_FLOOR')
    s=l['stair']
    for i in range(s['steps']):
        za=s['zStart']+(s['zEnd']-s['zStart'])*i/s['steps'];zb=s['zStart']+(s['zEnd']-s['zStart'])*(i+1)/s['steps']
        B(s['x'],[zb,za],[0,s['rise']*(i+1)/s['steps']],'AT_STEEL')
    B([-17.8,-16.4],[1.85,2],[3,4.05],'AT_RAIL');B([-13.4,-7.2],[1.85,2],[3,4.05],'AT_RAIL')
    B([-7.38,-7.2],[-6.8,2],[3,4.05],'AT_RAIL');B([-17.8,-7.2],[-6.8,-6.62],[3,4.05],'AT_RAIL')
    # Blockout hero objects match authored anchors; approach side stays open.
    for key,p in l['heroProps'].items():
        f=p['foundation'];B(f['x'],f['z'],f['y'],'AT_BRASS' if key in ('regulation','registry') else 'AT_PAINT')
        B(f['x'],f['z'],[f['y'][1],f['y'][1]+.13],'AT_COOL' if key=='panel' else 'AT_LIGHT')
    # Registration kiosk and waiting benches deliberately beside path.
    B([-2.4,2.4],[-.8,.2],[0,1.0],'AT_STEEL');B([-2.4,2.4],[-.8,.2],[1.0,1.15],'AT_BRASS')
    B([-6.1,-5.5],[5.9,8.2],[0,.55],'AT_PAINT');B([5.5,6.1],[6,8.4],[0,.55],'AT_PAINT')
    # Gate bulkhead isolates the next area across every ground corridor;
    # upper public archive stops before it, so no upper bypass exists.
    B([-18,-2.1],[-8.5,-7.9],[0,7.3]);B([2.1,18],[-8.5,-7.9],[0,7.3]);B([-2.1,2.1],[-8.5,-7.9],[3.1,7.3],'AT_STEEL')
    B([-2.45,-2.1],[-7.7,-7.4],[0,4.1],'AT_BRASS');B([2.1,2.45],[-7.7,-7.4],[0,4.1],'AT_BRASS')
    B([-2.45,2.45],[-7.7,-7.4],[3.15,3.5],'AT_LIGHT')
    # End threshold, no misleading route beyond shell.
    B([-3,3],[-27.7,-27.1],[0,5.3],'AT_STEEL');B([-3,3],[-27.1,-26.9],[5.0,5.3],'AT_LIGHT')
    world.append('}')
    # One development gate only; replacing the button with verified narrative
    # release is R1.04/R1.09. The production Site never serves this lab candidate.
    gate="hive_shift_story_gate" if story else l['devGate']['target'];world+=['{','"classname" "func_door"','"targetname" "'+gate+'"','"angle" "-1"','"speed" "96"','"wait" "-1"','"lip" "0"',brush([-2.1,2.1],[-8.5,-7.9],[0,3.1],'AT_STEEL'),'}']
    if not story:world+=['{','"classname" "func_button"','"target" "'+gate+'"','"spawnflags" "1"','"wait" "-1"',brush([2.9,3.5],[-7.85,-7.5],[1.1,2.0],'AT_LIGHT'),'}']
    x,y,z=l['spawn'];world.append(entity('info_player_start',origin=' '.join(map(str,point(x,z,y))),angle=90))
    for x,z,y,c,p in [(0,21,6,'240 194 129',600),(0,10,10,'255 192 120',730),(0,0,10,'242 200 138',740),(-13,13,4,'181 222 222',430),(-13,3,7,'150 205 228',450),(-12,-3,7,'150 202 230',420),(12,12,5,'255 180 105',430),(14,-3,4,'155 218 196',420),(0,-12,6,'233 190 119',540),(0,-23,5,'157 207 225',510),(-4,-15,4,'238 192 116',320)]:
        world.append(entity('light',origin=' '.join(map(str,point(x,z,y))),_light=f'{c} {p}'))
    (out/(map_name+'.map')).write_text('\n'.join(world)+'\n',encoding='ascii');(out/'shift-vii-layout.json').write_text(json.dumps(l,indent=2,ensure_ascii=False)+'\n')
def compile_map(out,tools,story=False):
    for tool,args in [('hlcsg',['-wadinclude','shift-vii.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:subprocess.run([str((tools/tool).resolve()),*args,'hive_shift_vii_story.map' if story else 'hive_shift_vii_r1.map'],cwd=out,check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--materials',type=Path,required=True);ap.add_argument('--tools',type=Path,required=True);ap.add_argument('--story',action='store_true');a=ap.parse_args();generate(a.output,a.materials,a.story);compile_map(a.output,a.tools,a.story)

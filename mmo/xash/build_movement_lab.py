"""Isolated native movement course. Not a production game map, no rewards.
Uses the verified generated Shift WAD. Tests physical standing/crouch hulls,
ordinary jump, duck-jump, air control and consecutive timed jumps in Xash.
"""
import argparse,subprocess,shutil
from pathlib import Path
from build_map import entity,point
from build_atrium import brush
MAP='hive_movement_lab'
def build(out,wad,tools):
    out.mkdir(parents=True,exist_ok=True);shutil.copyfile(wad,out/'shift-vii.wad')
    m=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "shift-vii.wad"','"message" "GOLDSRC MOVEMENT LAB"']
    def B(x,z,y,mat='AT_STONE'):m.append(brush(x,z,y,mat))
    B([-19,19],[-27,27],[-1,0],'AT_FLOOR');B([-19,19],[-27,27],[10,11],'AT_STEEL')
    for x in ([-19,-18],[18,19]):B(x,[-27,27],[0,10])
    for z in ([-27,-26],[26,27]):B([-18,18],z,[0,10])
    # Crouch passage: 1.35m clear opening versus 2m standing and 1m duck hull.
    B([-11,-7],[3,8],[1.35,2.5],'AT_PAINT');B([-11,-10.6],[3,8],[0,1.35]);B([-7.4,-7],[3,8],[0,1.35])
    B([-11,-7],[2.9,3],[2.1,2.5],'AT_COOL');B([-11,-7],[8,8.1],[2.1,2.5],'AT_COOL')
    # Ordinary raised platform, approach from south at stable floor elevation.
    B([7,11],[3,8],[0,.85],'AT_BRASS');B([7,11],[3,8],[.78,.85],'AT_PAINT')
    # Higher practice ledge. Actual ability to mount is measured, not claimed.
    B([7,11],[-6,-1],[0,1.3],'AT_STEEL');B([7,11],[-6,-1],[1.25,1.3],'AT_LIGHT')
    # Clear central run-up for airborne strafe and timed hops; floor markers.
    for z in [-18,-12,-6,0,6,12,18]: B([-3,3],[z-.035,z+.035],[0,.03],'AT_BRASS')
    m.append('}');m.append(entity('info_player_start',origin=' '.join(map(str,point(0,18,1.1))),angle=90))
    for x in [-9,0,9]:
        for z in [-17,0,17]:m.append(entity('light',origin=' '.join(map(str,point(x,z,7))),_light='245 220 175 650'))
    (out/(MAP+'.map')).write_text('\n'.join(m)+'\n',encoding='ascii')
    for tool,args in [('hlcsg',['-wadinclude','shift-vii.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:subprocess.run([str((tools/tool).resolve()),*args,MAP+'.map'],cwd=out,check=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--wad',type=Path,required=True);p.add_argument('--tools',type=Path,required=True);a=p.parse_args();build(a.output,a.wad,a.tools)

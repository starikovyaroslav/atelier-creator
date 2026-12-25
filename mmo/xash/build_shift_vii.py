"""Native Shift VII R1 greybox. No production story replacement, no external
assets: use the verified Atrium material palette as blockout orientation.
The lab-only gate button is physically used in the engine, not quest reward.
"""
import argparse,hashlib,json,subprocess,math,re
from pathlib import Path
from struct import pack
from PIL import Image
from build_map import entity,point
from build_atrium import brush,arch,prism
from build_material_lab import miptex
ROOT=Path(__file__).resolve().parent
LAYOUT=ROOT/'view/shift-vii-layout.json'
MATS=('AT_STONE','AT_STEEL','AT_FLOOR','AT_PAINT','AT_BRASS','AT_LIGHT','AT_COOL','AT_RAIL')
def generate(out,materials,story=False,art=False,reconstruction=False,industrial=False,shrine=False,gallery=False,atmosphere=False,service_atmosphere=False,archive_atmosphere=False,ration_atmosphere=False,hall_atmosphere=False):
    if atmosphere:
        if not gallery:raise ValueError("Intake requires gallery art")
        import shift_atmosphere
    if service_atmosphere:
        if not atmosphere:raise ValueError('Service atmosphere requires intake pass')
        import shift_service_atmosphere
    if archive_atmosphere:
        if not service_atmosphere:raise ValueError('Archive atmosphere requires service pass')
        import shift_archive_atmosphere
    if ration_atmosphere:
        if not archive_atmosphere:raise ValueError('Ration atmosphere requires archive pass')
        import shift_ration_atmosphere
    if hall_atmosphere:
        if not ration_atmosphere:raise ValueError('Hall identity requires ration atmosphere')
        import shift_hall_atmosphere
    if gallery and not shrine:raise ValueError("Gallery art requires shrine reconstruction")
    if shrine and not industrial:raise ValueError("Shrine art requires industrial reconstruction")
    if industrial and not reconstruction:raise ValueError('Industrial props require reconstruction')
    if reconstruction and not art:raise ValueError("Reconstruction requires art")
    subprocess.run(['node',str(ROOT/'validate_zone.mjs'),str(LAYOUT)],check=True)
    l=json.loads(LAYOUT.read_text());map_name="hive_shift_vii_art" if art else "hive_shift_vii_story" if story else l["map"];out.mkdir(parents=True,exist_ok=True)
    declared=json.loads((materials/'manifest.json').read_text());hashes={f['name']:f['sha256'] for entry in declared for f in entry['files']}
    chunks=[];entries=[];pos=12
    for name in ((MATS+('AT_RIB','AT_ARCHIVE','AT_SERVICE','AT_MARK','AT_FABRIC','AT_GRATE','AT_IRON') if art else MATS)+ (('AT_MARBLE','AT_MOSAIC','AT_MEDIEVAL') if shrine else ())):
        p=materials/(name+'.tga');raw=p.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=hashes[p.name]:raise ValueError('Unverified material '+name)
        data=miptex(name,Image.open(p).convert('RGB'));chunks.append(data);entries.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    if atmosphere:
        art_prints=shift_atmosphere.materials()
        if service_atmosphere:art_prints.update(shift_service_atmosphere.materials(materials))
        if archive_atmosphere:art_prints.update(shift_archive_atmosphere.materials(materials))
        if ration_atmosphere:art_prints.update(shift_ration_atmosphere.materials(materials))
        if hall_atmosphere:art_prints.update(shift_hall_atmosphere.materials(materials))
        for name,image in art_prints.items():
            data=shift_atmosphere.wad_texture(name,image)
            chunks.append(data)
            entries.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()))
            pos+=len(data)
    (out/'shift-vii.wad').write_bytes(pack('<4sii',b'WAD3',len(entries),pos)+b''.join(chunks)+b''.join(entries))
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "shift-vii.wad"','"message" "SHIFT VII - R1 GREYBOX LAB"']
    def B(x,z,y,mat='AT_STONE'):world.append(brush(x,z,y,mat))
    # Sealed space with one continuous ground floor; landmark arch and
    # side galleries at different heights. Real native hulls, no teleport.
    if art:
        for lo,hi,material in [(-19,-6.2,'AT_FLOOR'),(-6.2,6.2,'AT_GRATE'),(6.2,19,'AT_FLOOR')]:
            if shrine and material=='AT_GRATE':
                # Coplanar procession mosaic and flanking industrial deck;
                # no lip, collision protrusion, or fake overlay.
                B([lo,hi],[-29,.25],[-1,0],material)
                if atmosphere:shift_atmosphere.inlay(world)
                else:B([lo,hi],[6.3,29],[-1,0],material)
                for a,b,mat in [(lo,-2.4,material),(-2.4,2.4,'AT_MOSAIC'),(2.4,hi,material)]:B([a,b],[.25,6.3],[-1,0],mat)
            else:B([lo,hi],[-29,29],[-1,0],material)
    else:B([-19,19],[-29,29],[-1,0],'AT_FLOOR')
    B([-19,19],[-29,29],[16,17],'AT_STEEL')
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
    detail=[]
    if art:
        # Detail brushes retain authored physical geometry but do not
        # split the structural VIS portal tree.
        def B(x,z,y,mat='AT_STONE'):detail.append(brush(x,z,y,mat))
        # Outer wall-integrated buttresses, layered trim and high roof ribs.
        # Preserve the two side openings and every validated floor lane.
        for side in (-1,1):
            def xx(a,b):return [a,b] if side>0 else [-b,-a]
            for z in (-6.6,2.1,4.8,12.6,21.7):
                B(xx(6.35,6.8),[z-.35,z+.35],[0,8.4],'AT_RIB')
                B(xx(6.16,6.8),[z-.50,z+.50],[0,.7],'AT_STEEL')
                B(xx(6.18,6.8),[z-.46,z+.46],[5.7,6.1],'AT_BRASS')
                B(xx(6.12,6.8),[z-.53,z+.53],[8.1,8.6],'AT_RIB')
            for za,zb in [(-7.6,-5.4),(-1.5,6.8),(11.3,16.8),(21,23.7)]:
                B(xx(6.65,6.8),[za,zb],[1.0,1.16],'AT_BRASS')
                B(xx(6.56,6.8),[za,zb],[5.3,5.45],'AT_RIB')
            for z in (10,15.5,24):
                B(xx(6.45,6.8),[z-.25,z+.25],[6.6,10.9],'AT_STEEL')
        for z in (-4.5,6.1,13.9):
            detail.extend(arch(z+.53,[(-6.25,6.2),(-5.35,9.35),(-2.75,12.15),(0,14.25),(2.75,12.15),(5.35,9.35),(6.25,6.2)],.62,.34,'AT_RIB'))
        for x in (-3.8,3.8):B([x-.16,x+.16],[-5.0,20],[11.6,12.0],'AT_RIB')
        # Visible overhead luminaires and dark cloth panels create actual
        # alternating pools of light. Every new fixture is overhead or flush
        # with a wall (not a navigable-lane obstacle).
        for z in (() if reconstruction else (3.2,11.8,20.8)):
            B([-.12,.12],[z-.12,z+.12],[7.25,12.0],'AT_RAIL')
            B([-.62,.62],[z-.62,z+.62],[7.0,7.25],'AT_STEEL')
            B([-.48,.48],[z-.48,z+.48],[6.83,7.02],'AT_LIGHT')
            for x in (-.51,.51):B([x-.08,x+.08],[z-.54,z+.54],[6.75,7.0],'AT_BRASS')
        for side in (-1,1):
            def xx(a,b):return [a,b] if side>0 else [-b,-a]
            for z in (3.55,14.65,22.85):
                B(xx(6.61,6.79),[z-.74,z+.74],[2.9,5.18],'AT_FABRIC')
                B(xx(6.48,6.79),[z-.83,z+.83],[5.08,5.22],'AT_STEEL')
                B(xx(6.52,6.79),[z-.70,z+.70],[2.90,3.0],'AT_BRASS')
            for z in (2.1,12.6,21.7):
                B(xx(6.08,6.34),[z-.21,z+.21],[3.7,4.65],'AT_STEEL')
                B(xx(5.98,6.08),[z-.15,z+.15],[3.86,4.46],'AT_LIGHT')
        # Reference atmosphere: overhead pipe banks and cables with genuine
        # cross section, wall-integrated machine panels and hazard edges.
        # All above 4m or within the wall, so authored lanes stay clear.
        for side in (-1,1):
            def xx(a,b):return [a,b] if side>0 else [-b,-a]
            for y,x,r in [(6.75,4.92,.18),(7.32,5.42,.26),(8.1,5.85,.13)]:
                poly=[(side*x+math.cos(i*math.tau/8)*r,y+math.sin(i*math.tau/8)*r) for i in range(8)]
                detail.append(prism(poly,-6.6,24.9,'AT_IRON'))
                for z in (-5,2.65,8.9,15.2,22.6):
                    collar=[(side*x+math.cos(i*math.tau/8)*(r+.07),y+math.sin(i*math.tau/8)*(r+.07)) for i in range(8)]
                    detail.append(prism(collar,z-.18,z+.18,'AT_STEEL'))
            for z in (-6.5,2.2,4.8,12.6,21.7):
                B(xx(6.30,6.58),[z-.5,z+.5],[.8,3.38],'AT_IRON')
                B(xx(6.20,6.58),[z-.52,z+.52],[2.91,3.10],'AT_STEEL')
                for y in (1.05,1.55,2.1,2.65):B(xx(6.22,6.40),[z-.36,z+.36],[y,y+.07],'AT_RAIL')
            for z in (11.8,20.8):B(xx(5.65,6.0),[z-.14,z+.14],[4.8,8.9],'AT_IRON')
        for z in (5.6,14.3,22.4):
            for k in range(2):
                # Sagging cable along a cross-section of the actual nave.
                pts=[(-5.8,9.15+k*.3),(-4.3,8.2+k*.3),(-2.2,7.45+k*.3),(0,7.15+k*.3),(2.2,7.45+k*.3),(4.3,8.2+k*.3),(5.8,9.15+k*.3)]
                for (x,y),(u,v) in zip(pts,pts[1:]):
                    dx,dy=u-x,v-y;length=math.hypot(dx,dy);nx,ny=-dy/length*.09,dx/length*.09
                    detail.append(prism([(x+nx,y+ny),(u+nx,v+ny),(u-nx,v-ny),(x-nx,y-ny)],z+k*.22-.10,z+k*.22+.10,'AT_IRON'))
        for z in (-3.5,8.8,17.8):
            for side in (-1,1):
                x=side*5.95
                B([x-.18,x+.18],[z-.32,z+.32],[4.5,4.78],'AT_IRON')
                B([x-.07,x+.07],[z-.10,z+.10],[4.76,7.3],'AT_RAIL')
        # R3.08a reference v3: a suspended industrial transfer gantry, a
        # one-sided processing bay, deep steel wall reveals and more human
        # scale lamps. This is real native geometry, not a texture overlay.
        # Keep every low piece wall-flush and all plaza overhead structure
        # >=4.4m (well above classic GoldSrc jump/hull clearance).
        # The solid dark gantry lets the bright rear altar read as a focus.
        for x in (-5.0,5.0):
            B([x-.25,x+.25],[10.1,11.35],[4.4,8.15],'AT_IRON')
            B([x-.38,x+.38],[10.05,11.40],[4.42,4.72],'AT_STEEL')
        B([-5.35,5.35],[10.12,11.31],[6.02,6.39],'AT_IRON')
        B([-5.35,5.35],[10.08,10.33],[5.76,6.43],'AT_STEEL')
        B([-5.35,5.35],[11.12,11.37],[5.76,6.43],'AT_RIB')
        for x in (-4.2,-2.8,-1.4,0,1.4,2.8,4.2):
            B([x-.08,x+.08],[10.0,10.32],[6.34,7.32],'AT_RAIL')
            B([x-.08,x+.08],[11.12,11.43],[6.34,7.32],'AT_RAIL')
        for z in (10.06,11.37):
            B([-5.25,5.25],[z-.075,z+.075],[7.23,7.38],'AT_RAIL')
        for x,y in [(-3.9,5.6),(-2.15,4.95),(2.35,5.24),(4.25,5.55)]:
            B([x-.095,x+.095],[10.71,10.9],[y,6.0],'AT_IRON')
            B([x-.16,x+.16],[10.62,10.99],[y-.17,y+.05],'AT_STEEL')
        for x in (-3.3,3.3):
            B([x-.41,x+.41],[10.18,11.18],[5.54,5.82],'AT_IRON')
            B([x-.27,x+.27],[10.4,10.98],[5.48,5.55],'AT_LIGHT')
        # One-sided vaults: contrasting processing bank on east side and
        # darker civic record reveals west. Near-eye walls are no longer
        # identical repeated stone planes.
        for side in (-1,1):
            def xx(a,b):return [a,b] if side>0 else [-b,-a]
            for z in (-.05,3.35,15.12,22.20):
                B(xx(6.40,6.68),[z-.94,z+.94],[3.22,5.1],'AT_IRON')
                for dz in (-.94,.94):
                    B(xx(6.27,6.66),[z+dz-.12,z+dz+.12],[3.18,5.24],'AT_STEEL')
                B(xx(6.27,6.68),[z-.98,z+.98],[5.10,5.29],'AT_RIB')
                B(xx(6.27,6.68),[z-.98,z+.98],[3.12,3.28],'AT_BRASS')
                if side>0:
                    for y in (3.65,3.93,4.21,4.49,4.77):
                        B(xx(6.22,6.43),[z-.80,z+.80],[y,y+.09],'AT_RAIL')
                    B(xx(6.18,6.30),[z+.57,z+.67],[3.52,4.94],'AT_COOL')
                else:
                    for dz in (-.62,-.21,.21,.62):
                        B(xx(6.22,6.45),[z+dz-.06,z+dz+.06],[3.35,5.02],'AT_RAIL')
                    B(xx(6.18,6.30),[z-.69,z+.69],[4.93,5.04],'AT_LIGHT')
        # Moving the second visual layer closer to the registration creates
        # depth, without obscuring the physical approach to the clerk.
        for z in (-2.60,):
            detail.extend(arch(z,[(-6.16,5.6),(-5.1,8.8),(-2.6,11.3),(0,13.45),(2.6,11.3),(5.1,8.8),(6.16,5.6)],.66,.5,'AT_IRON'))
            detail.extend(arch(z+.39,[(-6.09,5.61),(-5.04,8.79),(-2.54,11.32),(0,13.39),(2.54,11.32),(5.04,8.79),(6.09,5.61)],.16,.20,'AT_BRASS'))
        # Side gallery overhead cable trays (no stairs/deck collision).
        for x in (-15.8,15.8):
            for y,d in ((7.5,.16),(7.96,.25)):
                B([x-d,x+d],[-6.8,21.8],[y,y+d],'AT_IRON')
            for z in (-4.0,2.0,7.8,13.3,19.5):
                B([x-.6,x+.6],[z-.09,z+.09],[7.38,7.58],'AT_STEEL')
                B([x-.08,x+.08],[z-.09,z+.09],[7.55,11.4],'AT_RAIL')
        for z in (13.0,4.0,-3.0):
            B([15.7,16.12],[z-.40,z+.4],[6.82,7.37],'AT_STEEL')
            B([15.68,16.05],[z-.28,z+.28],[6.74,6.86],'AT_COOL')
        # Flanking warning bands remain almost flush (one GoldSrc unit).
        for x in (-5.45,5.45):
            for za,zb in [(10.8,17.0),(-5.5,-2.0)]:
                B([x-.20,x+.20],[za,zb],[0,.028],'AT_MARK')
        # Three distinctive monumental focal silhouettes instead of a
        # repeated box corridor. The central fan is well above the walkable
        # gate; machine and record banks remain wall-integrated.
        center_y=9.05;fan_z=-7.98
        B([-4.65,4.65],[-8.18,-7.84],[7.3,12.15],'AT_IRON')
        for i in range(12):
            a=i*math.tau/12;b=(i+1)*math.tau/12
            poly=[(math.cos(a)*2.72,center_y+math.sin(a)*2.72),(math.cos(b)*2.72,center_y+math.sin(b)*2.72),(math.cos(b)*2.31,center_y+math.sin(b)*2.31),(math.cos(a)*2.31,center_y+math.sin(a)*2.31)]
            detail.append(prism(poly,fan_z+.14,fan_z+.45,'AT_STEEL'))
            if i%2==0:
                theta=a+.13;u,v=math.cos(theta),math.sin(theta);nx,ny=-v*.20,u*.20
                blade=[(u*.20+nx,center_y+v*.20+ny),(u*2.28+nx,center_y+v*2.28+ny),(u*2.22-nx,center_y+v*2.22-ny),(u*.20-nx,center_y+v*.20-ny)]
                detail.append(prism(blade,fan_z+.50,fan_z+.67,'AT_IRON'))
        hub=[(math.cos(i*math.tau/8)*.50,center_y+math.sin(i*math.tau/8)*.50) for i in range(8)]
        detail.append(prism(hub,fan_z+.52,fan_z+.78,'AT_BRASS'))
        for x in (-3.75,3.75):
            B([x-.23,x+.23],[-7.81,-7.46],[7.62,11.9],'AT_RIB')
            B([x-.07,x+.07],[-7.44,-7.35],[8.0,11.36],'AT_COOL')
        # Service transformer assembly beside, not on, the panel approach.
        B([17.15,17.82],[-5.95,-2.22],[.1,6.13],'AT_IRON')
        for z in (-5.72,-4.10,-2.48):
            B([16.88,17.30],[z-.21,z+.21],[.2,6.15],'AT_STEEL')
            B([16.78,16.90],[z-.12,z+.12],[2.0,5.3],'AT_COOL')
        for y in (1.15,3.35,5.72):
            B([16.78,17.28],[-5.97,-2.20],[y,y+.11],'AT_RAIL')
        # Archive's repeated narrow records alcoves with barred reveals and
        # small light strips, all outside the public staircase route.
        for z in (-5.8,-3.8,-1.8):
            B([-17.95,-17.28],[z-.57,z+.57],[3.02,5.98],'AT_IRON')
            B([-17.26,-17.15],[z-.45,z+.45],[5.0,5.15],'AT_LIGHT')
            for k in (-.38,-.12,.12,.38):
                B([-17.22,-17.13],[z+k-.036,z+k+.036],[3.2,4.92],'AT_RAIL')
        # The archive camera sees the north bulkhead rather than the
        # outer side wall. Give this facade an actual record repository
        # behind the deck railing (outside the walkable upper deck).
        for i,x in enumerate((-16.5,-14.4,-12.3,-10.2,-8.4)):
            span=.88 if i<4 else .72
            B([x-span,x+span],[-7.83,-7.30],[3.03,6.45],'AT_IRON')
            for dx in (-span,span):
                B([x+dx-.09,x+dx+.09],[-7.33,-7.08],[3.08,6.52],'AT_RIB')
            for y in (3.18,4.16,5.16,6.42):
                B([x-span,x+span],[-7.38,-7.04],[y,y+.12],'AT_STEEL')
            for row,y in enumerate((3.40,4.38,5.38)):
                for j,dx in enumerate((-.53,-.15,.26,.60)):
                    if i==4 and abs(dx)>.58:continue
                    # Vary box height/depth, leave a real shadow gap;
                    # no text pretending decorative shapes are clickable.
                    h=.55+.08*((i+j+row)%3);front=-7.15+.045*((i+j)%3)
                    B([x+dx-.13,x+dx+.13],[-7.42,front],[y,y+h],'AT_ARCHIVE' if (i+j)%3 else 'AT_PAINT')
                    B([x+dx-.105,x+dx+.105],[front,front+.045],[y+h*.64,y+h*.64+.07],'AT_BRASS')
            B([x-span+.16,x+span-.16],[-7.11,-7.00],[6.18,6.31],'AT_LIGHT' if i in (0,2,4) else 'AT_COOL')
        # A service bulkhead has real valve bodies behind the panel, not
        # uninterrupted concrete. Keep clear of the service return doorway.
        B([10.9,17.25],[-7.82,-7.38],[.35,6.40],'AT_IRON')
        for x in (11.25,13.25,15.25,17.0):
            B([x-.14,x+.14],[-7.45,-7.21],[.5,6.3],'AT_RIB')
        for x,y,r in ((12.22,4.45,.60),(14.30,4.7,.82),(16.32,3.8,.50)):
            outer=[(x+math.cos(i*math.tau/10)*r,y+math.sin(i*math.tau/10)*r) for i in range(10)]
            inner=[(x+math.cos(i*math.tau/10)*(r*.58),y+math.sin(i*math.tau/10)*(r*.58)) for i in range(10)]
            detail.append(prism(outer,-7.35,-7.00,'AT_STEEL'))
            detail.append(prism(inner,-7.02,-6.91,'AT_IRON'))
            B([x-.09,x+.09],[-6.91,-6.83],[y-r*.48,y+r*.48],'AT_BRASS')
            B([x-r*.48,x+r*.48],[-6.91,-6.83],[y-.09,y+.09],'AT_BRASS')
            B([x-.11,x+.11],[-7.28,-7.06],[.72,y-r],'AT_RAIL')
        for y in (1.45,2.82,5.75):
            B([11.18,17.12],[-7.24,-7.03],[y,y+.14],'AT_RAIL')
        B([11.50,12.38],[-7.01,-6.86],[5.6,5.76],'AT_COOL')
        B([15.65,16.63],[-7.01,-6.86],[5.6,5.76],'AT_LIGHT')
        # Public archive: coppergrey rail accents, upper inset records bays and
        # repeatable storage alcoves along the outer wall, never across stairs.
        for z in (-5.8,-3.8,-1.8,4.6,10.8,15.0,20.5):
            B([-17.8,-17.35],[z-.40,z+.40],[0,6.4],'AT_ARCHIVE')
            B([-17.65,-17.30],[z-.48,z+.48],[3.3,3.53],'AT_BRASS')
        for za,zb in [(-6.5,-4.5),(-4.1,-2.2)]:
            B([-17.8,-16.9],[za,zb],[3.02,5.8],'AT_ARCHIVE')
            for y in (3.45,4.35,5.25):
                B([-17.8,-16.82],[za,zb],[y,y+.09],'AT_STEEL')
        # Service aisles: conduit housings and mechanical wall vents.
        for z in (-5.8,-2.8,3.5,7.8,12,17,22):
            B([17.4,18],[z-.4,z+.4],[0,6.7],'AT_SERVICE')
            B([17.22,17.52],[z-.55,z+.55],[2.3,2.55],'AT_MARK')
        for y in (4.7,5.2,5.75):B([17.18,17.42],[-6.8,23],[y,y+.16],'AT_RAIL')
        for za,zb in [(-5.9,-3.8),(9.8,13.6),(18.2,22.4)]:
            B([17.18,17.4],[za,zb],[.65,2.0],'AT_SERVICE')
        # Real supports for the hero signage; they remain inside existing
        # registration and distribution counter footprints.
        for x in (-2.25,2.25):B([x-.13,x+.13],[-.8,.2],[1.15,3.75],'AT_RIB')
        B([-2.4,2.4],[-.8,.2],[3.62,3.82],'AT_BRASS')
        for x in (-5.0,-3.0):B([x-.10,x+.10],[-16.7,-15.8],[1.10,3.12],'AT_RIB')
        B([-5.2,-2.8],[-16.7,-15.8],[3.02,3.18],'AT_BRASS')
        # High frame and lintel over the same physical ration gate.
        B([-3.05,-2.5],[-7.7,-7.42],[0,5.3],'AT_RIB')
        B([2.5,3.05],[-7.7,-7.42],[0,5.3],'AT_RIB')
        B([-3.1,3.1],[-7.7,-7.39],[3.6,4.15],'AT_BRASS')
        B([-2.8,2.8],[-7.72,-7.38],[4.16,4.44],'AT_RIB')
        # Occupied ration hall. Wall chambers and overhead beams stay outside
        # the route and counter clearance, not clutter under the player's feet.
        for z in (-12.4,-17.2,-22.3):
            B([-17.8,-17.3],[z-.55,z+.55],[0,7.5],'AT_RIB')
            B([17.3,17.8],[z-.55,z+.55],[0,7.5],'AT_RIB')
            B([-17.8,17.8],[z-.24,z+.24],[7.5,8.05],'AT_STEEL')
        for x in (-4.2,4.2):B([x-.25,x+.25],[-27.0,-26.7],[0,5.8],'AT_RIB')
        if reconstruction:
            # The same original circulation, re-dressed as a lit civic
            # shrine rather than a generic factory hall. All artwork rests
            # on actual wall or overhead architecture, no floor-blocking
            # collision in the validated main aisle. Ready source cage
            # lights mount beneath these physical stems and emitting bulbs.
            for z,top in [(19.1,5.95),(11.8,5.65),(3.2,6.30)]:
                B([-.073,.073],[z-.073,z+.073],[top,9.40],'AT_IRON')
                B([-.13,.13],[z-.13,z+.13],[top,top+.15],'AT_BRASS')
                # Actual source lamp is approx .75m tall and 1.16m wide.
                B([-.43,.43],[z-.10,z+.10],[top-.76,top-.71],'AT_LIGHT')
            # Actual wall armature for original monumental cast Aquila.
            B([-2.70,2.70],[-7.78,-7.30],[5.22,7.26],'AT_IRON')
            B([-2.80,-2.62],[-7.64,-7.25],[5.2,7.29],'AT_BRASS')
            B([2.62,2.80],[-7.64,-7.25],[5.2,7.29],'AT_BRASS')
            B([-2.8,2.8],[-7.64,-7.25],[7.12,7.29],'AT_BRASS')
            B([-2.8,2.8],[-7.64,-7.25],[5.16,5.30],'AT_BRASS')
            B([-2.78,2.78],[-7.65,-7.27],[4.42,5.26],'AT_IRON')
            # Readable oath lintel above the Aquila rather than hidden
            # behind the registration counter. Real bronze frame/backplane.
            B([-2.81,2.81],[-7.77,-7.30],[7.27,8.28],'AT_IRON')
            B([-2.90,2.90],[-7.62,-7.19],[8.15,8.28],'AT_BRASS')
            for x in (-2.81,2.81):
                B([x-.09,x+.09],[-7.62,-7.19],[7.27,8.28],'AT_BRASS')
            # Two original flag mounts, tall cloth trims; lower ready
            # wrought-iron gate ornaments sit on the actual wall.
            for x in (-4.85,4.85):
                B([x-.96,x+.96],[-7.64,-7.21],[7.10,7.28],'AT_BRASS')
                B([x-.91,x-.83],[-7.55,-7.27],[3.38,7.12],'AT_IRON')
                B([x+.83,x+.91],[-7.55,-7.27],[3.38,7.12],'AT_IRON')
            # Close focal identity, an embossed bronze plaque physically
            # fastened to the existing transfer gantry, clear below 5m.
            B([-2.16,2.16],[11.28,11.48],[5.38,6.93],'AT_IRON')
            B([-2.23,2.23],[11.45,11.57],[5.32,5.49],'AT_BRASS')
            B([-2.23,2.23],[11.45,11.57],[6.79,6.96],'AT_BRASS')
            for x in (-2.18,2.18):B([x-.10,x+.10],[11.44,11.57],[5.32,6.96],'AT_BRASS')
            # Side-mounted original cloth artwork, bracket above it.
            for side in (-1,1):
                def xx(a,b):return [a,b] if side>0 else [-b,-a]
                B(xx(6.15,6.58),[13.65,15.65],[5.25,5.42],'AT_BRASS')
                # Sacred reliquary wall plinth, reachable but not in path.
                B(xx(6.33,6.62),[16.12,17.24],[.95,1.16],'AT_BRASS')
            # Original cargo and generator have actual bounded physical
            # bases in the outer gallery, outside the tested route.
            B([-17.27,-14.73],[16.65,18.85],[0,.15],'AT_STEEL')
            B([-17.10,-14.90],[16.82,18.68],[.15,1.88],'CLIP')
            B([15.95,17.98],[13.35,15.55],[0,.16],'AT_SERVICE')
            B([16.06,17.95],[13.52,15.33],[.16,3.56],'CLIP')
            # Public circulation looks used: human-scale intake stations,
            # cargo inspection bay, waiting dividers and lit utility banks.
            # All lie beside the native centre aisle (x +/-2.4 unobstructed),
            # above the two gallery crossings at z=9 and -3.5, not over them.
            # Asymmetric booths create a distinct silhouette on each side.
            for side,z1,z2 in ((-1,13.1,14.35),(1,15.3,16.55)):
                def xx(a,b):return [a,b] if side>0 else [-b,-a]
                B(xx(5.02,6.40),[z1,z2],[0,.16],'AT_STEEL')
                B(xx(5.22,6.40),[z1+.12,z2-.12],[.16,.90],'AT_IRON')
                B(xx(5.06,6.42),[z1,z2],[.90,1.06],'AT_BRASS')
                B(xx(5.04,5.15),[z1+.18,z2-.18],[.26,.85],'AT_RIB')
                for z in (z1+.21,z2-.21):
                    B(xx(5.18,6.38),[z-.08,z+.08],[1.06,2.46],'AT_RIB')
                B(xx(5.18,6.42),[z1,z2],[2.40,2.55],'AT_STEEL')
                B(xx(5.08,5.23),[z1+.15,z2-.15],[2.30,2.40],'AT_LIGHT')
                # Recessed local instrument bank, readable at eye height.
                B(xx(6.18,6.40),[z1+.12,z2-.12],[1.08,2.28],'AT_SERVICE')
                for j in range(4):
                    a=z1+.22+j*.20
                    B(xx(6.10,6.19),[a,a+.12],[1.52,1.76],'AT_COOL' if j==1 else 'AT_IRON')
                    B(xx(6.06,6.11),[a,a+.12],[1.29,1.38],'AT_BRASS')
            # Waiting dividers are waist-height real geometry, with gaps for
            # crossing the queue. Posts and two metal bars, not solid walls.
            for side,z1,z2 in ((-1,16.2,18.25),(-1,19.1,20.1),(1,17.0,19.0)):
                x=side*2.68
                for z in (z1,z2):
                    B([x-.15,x+.15],[z-.15,z+.15],[0,.10],'AT_STEEL')
                    B([x-.065,x+.065],[z-.065,z+.065],[.10,1.02],'AT_RIB')
                    B([x-.10,x+.10],[z-.10,z+.10],[.98,1.10],'AT_BRASS')
                for y in (.44,.88):
                    B([x-.055,x+.055],[z1,z2],[y,y+.085],'AT_RIB')
            # Covered cargo inspection alcove and physical crate foundation.
            B([3.80,6.26],[20.25,22.85],[0,.22],'AT_STEEL')
            if industrial:B([4.40,5.92],[21.01,22.09],[.22,1.58],'CLIP')
            else:B([4.26,6.10],[20.44,22.66],[.22,1.96],'CLIP')
            B([3.75,6.55],[20.16,22.94],[3.25,3.52],'AT_STEEL')
            B([3.75,3.93],[20.16,20.37],[0,3.25],'AT_RIB')
            B([3.75,3.93],[22.72,22.94],[0,3.25],'AT_RIB')
            B([3.75,3.85],[20.50,22.60],[3.14,3.25],'AT_COOL')
            # Opposite wall: a bank of human-scale vertical lockers behind
            # a copper service rail. Distinct from the archive upstairs.
            for z in (20.55,21.38,22.21):
                B([-6.45,-5.40],[z-.38,z+.38],[0,2.32],'AT_IRON')
                B([-5.43,-5.31],[z-.34,z+.34],[.17,2.17],'AT_SERVICE')
                B([-5.31,-5.23],[z-.21,z+.21],[1.55,1.67],'AT_BRASS')
                for y in (1.86,2.02):
                    B([-5.31,-5.25],[z-.24,z+.24],[y,y+.045],'AT_RAIL')
            B([-5.35,-5.22],[20.12,22.67],[2.31,2.45],'AT_BRASS')
            # Ration hall side distribution cages. They are actual supports,
            # clear of the ration desk and native gate-to-exit route.
            for z in (-11.9,-20.3):
                B([12.8,16.4],[z-.95,z+.95],[0,.15],'AT_STEEL')
                if industrial:B([13.89,15.41],[z-.53,z+.53],[.15,1.53],'CLIP')
                else:B([13.71,15.59],[z-1.10,z+1.10],[.15,1.90],'CLIP')
                B([12.8,16.45],[z-.95,z+.95],[.15,.23],'AT_BRASS')
                for x in (13.0,14.6,16.2):
                    B([x-.10,x+.10],[z-.92,z-.74],[1.27,3.65],'AT_RIB')
                B([12.85,16.45],[z-.95,z-.68],[3.6,3.77],'AT_STEEL')
                B([12.95,16.35],[z-.66,z-.55],[3.52,3.65],'AT_LIGHT')
            if industrial:
                # Real CC0 Gothic sculpture, physically supported inside
                # the shrine bay, clear of both native side routes.
                B([-5.67,-3.85],[-7.54,-5.73],[0,.69],'AT_MARBLE' if shrine else 'AT_RIB')
                B([-5.76,-3.76],[-7.62,-5.64],[.69,.82],'AT_BRASS')
                B([-5.53,-3.99],[-7.43,-5.92],[.82,2.50],'CLIP')
                B([-5.47,-4.04],[-7.56,-7.38],[2.54,2.66],'AT_LIGHT')
                # Service cart, metal drums and smaller actual cargo; no
                # decorative mesh can become a pass-through collision trap.
                B([15.51,17.09],[10.24,11.30],[0,1.38],'CLIP')
                for x,z in ((16.85,12.25),(6.02,22.35),(16.0,-11.9),(16.0,-20.3)):
                    B([x-.305,x+.305],[z-.305,z+.305],[0,.93],'CLIP')
                if shrine:
                    # High masonry tracery and real raised, layered plinths in
                    # the sealed bulkhead above/behind the existing landmarks.
                    # Nothing projects into the ground navigation crossings.
                    for x in (-4.88,4.88):
                        B([x-1.36,x+1.36],[-7.86,-7.66],[7.32,11.15],'AT_MEDIEVAL')
                        for sign in (-1,1):
                            col=x+sign*1.20
                            B([col-.095,col+.095],[-7.70,-7.44],[7.34,9.38],'AT_MARBLE')
                            B([col-.16,col+.16],[-7.65,-7.38],[7.34,7.52],'AT_BRASS')
                        detail.extend(arch(-7.52,[(x-1.20,9.28),(x-.83,9.98),(x,10.93),(x+.83,9.98),(x+1.20,9.28)],.14,.19,'AT_MARBLE'))
                        B([x-.06,x+.06],[-7.64,-7.44],[7.5,10.33],'AT_BRASS')
                    for x in (-3.04,3.04):
                        B([x-.11,x+.11],[-7.65,-7.30],[4.36,8.45],'AT_MARBLE')
                        for y in (4.36,5.20,7.27,8.30):B([x-.19,x+.19],[-7.62,-7.27],[y,y+.14],'AT_BRASS')
                    # Beveled dark masonry backdrop immediately behind the
                    # narrow Gothic statue without covering the model.
                    B([-5.62,-3.92],[-7.74,-7.64],[.84,3.20],'AT_MEDIEVAL')
                    detail.extend(arch(-7.50,[(-5.60,2.25),(-5.33,2.82),(-4.77,3.33),(-4.22,2.82),(-3.94,2.25)],.10,.1,'AT_MARBLE'))
                    # Lamps under the pillars, placed above player height.
                    for side,z in ((-1,3.40),(1,4.25),(-1,10.95),(1,11.45)):
                        x=side*6.45
                        B([x-.13,x+.13],[z-.35,z+.35],[2.9,3.08],'AT_STEEL')
                        B([x-.095,x+.095],[z-.26,z+.26],[2.92,3.0],'AT_LIGHT')
                    if gallery:
                        # Working engineer's bench in the sealed side-wall
                        # niche, clear of x=11.5 and z=9 native circulation.
                        B([7.25,8.36],[4.22,5.95],[.93,1.08],'AT_STEEL')
                        for z in (4.37,5.78):B([7.40,8.20],[z-.10,z+.10],[0,.93],'AT_RIB')
                        B([7.25,7.48],[4.22,5.95],[1.08,2.42],'AT_SERVICE')
                        B([7.43,7.63],[4.41,5.76],[2.16,2.26],'AT_COOL')
                        B([7.60,8.00],[4.75,5.47],[1.08,1.74],'CLIP')
                        for z in (5.1,.5):
                            B([7.22,7.48],[z-.20,z+.20],[2.94,3.19],'AT_BRASS')
                        B([7.23,7.45],[2.78,6.25],[4.04,4.26],'AT_RIB')
                        # Record drawer and ration tool chest physically
                        # present at their native measured source bounds.
                        B([-17.29,-16.51],[11.55,12.85],[0,.15],'AT_MEDIEVAL')
                        B([-17.20,-16.61],[11.59,12.81],[.15,1.36],'CLIP')
                        B([-7.66,-6.74],[-16.65,-15.95],[0,.22],'AT_STEEL')
                        B([-7.58,-6.87],[-16.52,-16.08],[.22,.88],'CLIP')

    intake_detail=[]
    if atmosphere:shift_atmosphere.intake(intake_detail)
    if service_atmosphere:shift_service_atmosphere.detail(intake_detail)
    if archive_atmosphere:shift_archive_atmosphere.detail(intake_detail)
    if ration_atmosphere:shift_ration_atmosphere.detail(intake_detail)
    if hall_atmosphere:shift_hall_atmosphere.detail(intake_detail)
    world.append('}')
    if detail:world+=['{','"classname" "func_detail"','"zhlt_detaillevel" "1"',*detail,'}']
    # Art-only desk signage and fittings must not narrow the existing player/NPC hulls.
    # VHLT merges these into the world model and skips their generated clipping hulls.
    if intake_detail:world+=['{','"classname" "func_detail"','"zhlt_detaillevel" "1"','"zhlt_noclip" "1"',*intake_detail,'}']
    # One development gate only; replacing the button with verified narrative
    # release is R1.04/R1.09. The production Site never serves this lab candidate.
    gate="hive_shift_story_gate" if (story or art) else l['devGate']['target'];world+=['{','"classname" "func_door"','"targetname" "'+gate+'"','"angle" "-1"','"speed" "96"','"wait" "-1"','"lip" "0"',brush([-2.1,2.1],[-8.5,-7.9],[0,3.1],'AT_STEEL'),'}']
    if not (story or art):world+=['{','"classname" "func_button"','"target" "'+gate+'"','"spawnflags" "1"','"wait" "-1"',brush([2.9,3.5],[-7.85,-7.5],[1.1,2.0],'AT_LIGHT'),'}']
    x,y,z=l['spawn'];world.append(entity('info_player_start',origin=' '.join(map(str,point(x,z,y))),angle=90))
    lights=[(0,21,6,'240 194 129',600),(0,10,10,'255 192 120',730),(0,0,10,'242 200 138',740),(-13,13,4,'181 222 222',430),(-13,3,7,'150 205 228',450),(-12,-3,7,'150 202 230',420),(12,12,5,'255 180 105',430),(14,-3,4,'155 218 196',420),(0,-12,6,'233 190 119',540),(0,-23,5,'157 207 225',510),(-4,-15,4,'238 192 116',320)]
    if art:
        # Restrained fill plus real spotlights from visible fixtures. The
        # same world collision and target locations are maintained.
        lights=[(0,21,5,'91 113 119',130),(0,12,8,'94 116 122',82),(0,2,5.8,'147 129 99',175),(-2.4,1.7,3.4,'249 194 112',390),(2.4,1.7,3.4,'249 194 112',390),(-5,4,5.3,'182 139 91',120),(5,4,5.3,'168 139 104',120),(-3.3,10.6,5.30,'240 170 94',145),(3.3,10.6,5.30,'242 184 112',150),(-13,13,4,'133 198 200',290),(-13,3,6.8,'132 198 183',325),(-13,-3,6.8,'107 168 164',290),(-12.3,-5.8,5.9,'230 185 121',135),(14.1,-6.4,4.7,'128 206 183',155),(12,12,4.4,'132 185 211',240),(14,-3,3.8,'116 204 171',440),(0,-6,5.4,'222 160 81',245),(0,-6.8,10.6,'115 175 195',360),(0,-12,6,'138 153 142',210),(-4,-15,4,'252 210 140',430),(0,-23,5,'128 174 200',240)]
        spots=[((0,11.8,6.60),(0,12,0),'165 219 231',1400),((0,20.8,6.60),(0,20,0),'174 214 225',1250),((0,3.2,6.60),(0,2,0),'252 204 132',1250),((-13,3,6.4),(-12,.3,3),'133 208 200',1000),((14,-3,5.1),(14,-3.9,0),'122 220 201',1150),((-4,-15,5.5),(-4,-15,0),'255 203 125',1200)]
        if reconstruction:
            # One coherent colour story: cool shadowed industrial bays,
            # warm practicals and increasingly golden sacred focal planes.
            # Leave task approach lighting readable in side galleries.
            lights=[(0,23,4.6,'102 133 153',95),(0,17.75,4.8,'233 175 93',115),
              (0,11.6,4.65,'225 166 95',175),(0,3.2,5.20,'247 187 100',370),
              (-4.9,3.2,3.2,'163 110 70',135),(4.9,3.2,3.2,'138 160 168',100),
              (-2.1,-5.75,6.0,'255 185 86',230),(2.1,-5.75,6.0,'255 185 86',230),
              (-4.9,-5.6,5.0,'247 147 69',165),(4.9,-5.6,5.0,'247 147 69',165),
              (-13,13,4,'112 170 187',245),(-13,3,6.8,'121 180 185',305),(-13,-3,6.8,'105 153 163',270),
              (12,12,4.4,'117 182 205',260),(14,-3,3.8,'107 200 162',410),
              (0,-6.8,10.6,'109 159 185',270),
              (-5.1,21.6,2.55,'147 185 194',140),(4.4,21.5,2.95,'134 204 210',210),
              (-5.0,13.7,2.2,'244 177 84',175),(5.0,15.9,2.2,'213 158 92',165),
              (0,-6.6,8.05,'255 194 101',160),(13.3,-12,2.8,'223 174 102',150),
              (13.3,-20.3,2.8,'166 214 208',150),(0,-12,6,'136 143 130',210),
              (-4,-15,4,'250 204 132',430),(0,-23,5,'128 174 200',240)]
            spots=[((0,19.1,5.10),(0,19.1,0),'255 191 104',2350),
              ((0,11.8,4.80),(0,11.9,0),'177 214 229',1950),
              ((0,3.2,5.45),(0,2.1,0),'255 196 107',2500),
              ((-3.9,-3.0,5.1),(-.7,-7.4,6.1),'255 196 105',2000),
              ((3.9,-3.0,5.1),(.7,-7.4,6.1),'255 196 105',2000),
              ((-4.5,12.8,4.6),(-6.2,14.65,3.7),'255 184 91',1050),
              ((4.5,12.8,4.6),(6.2,14.65,3.7),'255 184 91',1050),
              ((-13,3,6.4),(-12,.3,3),'130 195 195',1000),
              ((14,-3,5.1),(14,-3.9,0),'122 220 201',1150),
              ((-4,-15,5.5),(-4,-15,0),'255 203 125',1200)]
        if shrine:
            # Practicals set a deliberately warm shrine against cool work
            # galleries: small visible fixtures, not globally lifting grey.
            lights=[(x,z,y,c,round(p*.72) if -8<z<14 and abs(x)<6 else p) for x,z,y,c,p in lights]
            spots += [((-4.7,-4.3,4.1),(-4.75,-6.4,1.55),'255 197 112',2850),
                      ((-3.9,-3.7,5.4),(-4.8,-7.55,9.45),'236 172 89',1850),
                      ((4.3,-3.6,5.4),(4.8,-7.55,9.45),'158 206 242',1400),
                      ((-5.95,3.4,2.88),(-4.8,3.4,.05),'255 187 87',700),
                      ((5.95,4.25,2.88),(4.8,4.25,.05),'187 222 248',640)]
            if gallery:
                lights += [(9.2,5.6,2.65,'220 150 85',140),(-15.9,11.9,2.55,'178 208 220',180),(-6.8,-15.3,2.3,'242 196 112',160)]
                spots += [((7.75,5.1,3.04),(8.35,5.1,1.0),'255 184 84',1000),((7.75,.5,3.04),(9.0,.5,.3),'165 212 238',880)]
        if atmosphere:shift_atmosphere.lighting(lights,spots)
        if service_atmosphere:shift_service_atmosphere.lighting(lights,spots)
        if archive_atmosphere:shift_archive_atmosphere.lighting(lights,spots)
        if ration_atmosphere:shift_ration_atmosphere.lighting(lights,spots)
        if hall_atmosphere:shift_hall_atmosphere.lighting(lights,spots)
        for i,(origin,target,color,power) in enumerate(spots):
            name='shift_spot_'+str(i)
            world.append(entity('info_target',targetname=name,origin=' '.join(map(str,point(*target)))))
            world.append(entity('light_spot',origin=' '.join(map(str,point(*origin))),target=name,_light=f'{color} {power}',_cone='24',_cone2='43'))
    for x,z,y,c,p in lights:
        world.append(entity('light',origin=' '.join(map(str,point(x,z,y))),_light=f'{c} {p}'))
    # Optional measured texture physical repeat, per manifest; original
    # blockout palettes retain their exact coordinates and size.
    # 128px WAD miptex, 36 units/metre; coordinates affect baked lightmap
    # subdivisions as well as high-res runtime companion textures.
    scales={r['material']:float(r['textureScale']) for r in declared if 'textureScale' in r}
    if reconstruction:
        # Subdivide the long native lightmapped deck into a tighter repeat.
        # Keep the authored macro panel pattern, unlike the flat v1 scan-only pass.
        scales.update(AT_GRATE=.45,AT_FLOOR=.65)
    text='\n'.join(world)+'\n'
    if scales:
        for material,scale in scales.items():
            if not .05<=scale<=2:raise ValueError('Invalid material scale '+material)
            text=re.sub(r'(?m)( '+re.escape(material)+r' 0 0 0 )1 1$',lambda m:m.group(1)+f'{scale:.6f} {scale:.6f}',text)
    (out/(map_name+'.map')).write_text(text,encoding='ascii');(out/'shift-vii-layout.json').write_text(json.dumps(l,indent=2,ensure_ascii=False)+'\n')
def compile_map(out,tools,story=False,art=False):
    for tool,args in [('hlcsg',['-wadinclude','shift-vii.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:subprocess.run([str((tools/tool).resolve()),*args,'hive_shift_vii_art.map' if art else 'hive_shift_vii_story.map' if story else 'hive_shift_vii_r1.map'],cwd=out,check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--materials',type=Path,required=True);ap.add_argument('--tools',type=Path,required=True);ap.add_argument('--story',action='store_true');ap.add_argument('--art',action='store_true');ap.add_argument('--reconstruction',action='store_true');ap.add_argument('--industrial',action='store_true');ap.add_argument('--shrine',action='store_true');ap.add_argument('--gallery',action='store_true');ap.add_argument('--atmosphere',action='store_true');ap.add_argument('--service-atmosphere',action='store_true');ap.add_argument('--archive-atmosphere',action='store_true');ap.add_argument('--ration-atmosphere',action='store_true');ap.add_argument('--hall-atmosphere',action='store_true')
    a=ap.parse_args()
    generate(a.output,a.materials,a.story,a.art,a.reconstruction,a.industrial,a.shrine,a.gallery,a.atmosphere,a.service_atmosphere,a.archive_atmosphere,a.ration_atmosphere,a.hall_atmosphere)
    compile_map(a.output,a.tools,a.story,a.art)

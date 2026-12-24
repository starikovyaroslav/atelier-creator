"""Visual-only service gallery dressing for the Shift VII native BSP.

The machines are world fiction rather than new interaction targets. Original
paint/lettering, existing verified material texture, sealed north supply bank.
All shapes here enter the separate no-clip detail group. Dimensions in metres.
"""
from pathlib import Path
from math import cos, sin, tau
import random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from build_atrium import brush, prism
from shift_atmosphere import printed, FONT, INK, BONE, BRONZE


def steel_background(materials: Path, size: tuple[int, int], tint: tuple[int,int,int]):
    """Use the already verified project service-metal pack, with restrained tint."""
    base=Image.open(materials/'AT_SERVICE.tga').convert('RGB').resize(size,Image.Resampling.LANCZOS)
    base=ImageEnhance.Contrast(base).enhance(0.85)
    return Image.blend(base,Image.new('RGB',size,tint),0.66)



def worn_edges(surface, seed, substrate, wear=0.16):
    """Localized chipped enamel along corners and fasteners; keep readouts clean."""
    rng=random.Random(seed);d=ImageDraw.Draw(surface);w,h=surface.size
    for _ in range(round(2*(w+h)*wear)):
        side=rng.randrange(4)
        off=int(rng.expovariate(.29))
        x,y=((rng.randrange(w),off) if side==0 else (rng.randrange(w),h-1-off) if side==1 else (off,rng.randrange(h)) if side==2 else (w-1-off,rng.randrange(h)))
        if not (0<=x<w and 0<=y<h):continue
        d.line((x,y,min(w-1,x+rng.choice([0,1,1,2,4])),y),fill=substrate)
    return surface




def instruction_plate(materials: Path):
    img=steel_background(materials,(384,128),(19,38,43)); d=ImageDraw.Draw(img)
    d.rectangle((3,3,380,124),outline='#847a61',width=3)
    d.rectangle((10,10,373,117),outline='#416c76',width=2)
    d.rectangle((15,18,368,58),fill='#143b44');d.rectangle((16,60,367,110),fill='#202c2f')
    font=lambda n:ImageFont.truetype(FONT,n)
    d.text((192,39),'МАГИСТРАЛЬ VII',font=font(31),fill='#c0f1ed',anchor='mm')
    d.text((192,84),'ПОДАЧА · СЕКТОР VII',font=font(25),fill='#ddceb0',anchor='mm')
    for x in (8,375):
        for y in (8,119):d.ellipse((x-3,y-3,x+3,y+3),fill=INK,outline='#b39a69',width=1)
    return worn_edges(img,171,'#7e674b')


def dial_plate(materials: Path):
    img=steel_background(materials,(192,192),(27,36,37));d=ImageDraw.Draw(img)
    c=(96,83);r=69
    d.ellipse((c[0]-r-4,c[1]-r-4,c[0]+r+4,c[1]+r+4),fill='#0e1a1e',outline='#a07a4d',width=3)
    d.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill='#ddd1aa',outline='#524e40',width=2)
    for i in range(25):
        a=(i/24*.76+.12)*tau
        inner=r-(12 if i%4==0 else 6)
        q=lambda radius:(c[0]+radius*cos(a),c[1]+radius*sin(a))
        d.line((q(inner),q(r-4)),fill='#394344' if i<19 else '#9a3925',width=2 if i%4==0 else 1)
    for idx,txt in ((4,'I'),(12,'II'),(20,'III')):
        a=(idx/24*.76+.12)*tau;pos=(c[0]+43*cos(a),c[1]+43*sin(a))
        d.text(pos,txt,font=ImageFont.truetype(FONT,10),fill=INK,anchor='mm')
    a=(17/24*.76+.12)*tau
    d.polygon([(c[0]-3*sin(a),c[1]+3*cos(a)),(c[0]+53*cos(a),c[1]+53*sin(a)),(c[0]+3*sin(a),c[1]-3*cos(a))],fill='#923b26')
    d.ellipse((93,80,99,86),fill='#222829')
    d.text((96,130),'VII-04',font=ImageFont.truetype(FONT,12),fill=INK,anchor='mm')
    d.rectangle((12,159,179,181),fill='#151d20',outline='#786448',width=1)
    d.text((96,170),'НЕ ВСКРЫВАТЬ',font=ImageFont.truetype(FONT,13),fill='#e4cca4',anchor='mm')
    # Very faint curved rim grime/glass scratches: do not destroy gauge ticks.
    layer=Image.new('RGBA',img.size,(0,0,0,0));g=ImageDraw.Draw(layer)
    g.arc((31,18,161,148),205,310,fill=(30,40,35,90),width=2)
    g.arc((35,22,157,144),200,235,fill=(255,247,205,85),width=2)
    g.line((58,45,63,38,77,31),fill=(255,255,220,48),width=2)
    img=Image.alpha_composite(img.convert('RGBA'),layer).convert('RGB')
    return worn_edges(img,172,'#665b44',.07)


def repair_tag(materials: Path):
    img=steel_background(materials,(160,192),(62,36,28));d=ImageDraw.Draw(img)
    d.rounded_rectangle((14,7,150,185),radius=6,fill='#bb9566',outline='#473226',width=4)
    d.ellipse((73,15,87,29),fill='#242a28',outline='#69543c')
    d.rectangle((24,36,137,69),fill='#762c22')
    d.text((81,51),'РЕМОНТ',font=ImageFont.truetype(FONT,21),fill='#f4ddba',anchor='mm')
    d.text((81,85),'VII · 004',font=ImageFont.truetype(FONT,18),fill=INK,anchor='mm')
    for n in range(5):
        d.line((29,108+n*9,134-(n%3)*16,108+n*9),fill='#786347',width=2)
    d.ellipse((98,140,132,174),outline='#862a20',width=4)
    d.line((103,169,130,142),fill='#862a20',width=4)
    return worn_edges(img,173,'#976f46',.11)


def materials(material_dir):
    return {'VII_SVC_SIGN':instruction_plate(material_dir),
            'VII_SVC_DIAL':dial_plate(material_dir),
            'VII_SVC_TAG':repair_tag(material_dir)}


def detail(out):
    """Raised instrument cluster on existing service bulkhead; no floor occupation."""
    def add(x,z,y,m):out.append(brush(x,z,y,m))
    # Existing north wall starts at z=-7.38 with valve piping. The cluster
    # sits in the unused horizontal band between pipes at y=1.45 and 2.82.
    # It faces the worker and the player at the service panel approach.
    add([11.64,14.18],[-7.07,-6.83],[1.68,2.52],'AT_IRON')
    add([11.58,14.24],[-6.94,-6.77],[1.65,1.76],'AT_BRASS')
    add([11.58,14.24],[-6.94,-6.77],[2.46,2.56],'AT_BRASS')
    for x in (11.64,14.18):add([x-.07,x+.07],[-6.95,-6.78],[1.74,2.48],'AT_RIB')
    out.append(printed([11.73,14.09],[-6.83,-6.76],[1.78,2.44],'VII_SVC_SIGN',(384,128)))
    # Round pressure-vessel face bolted onto a vertical backplate; actual
    # 3D surround, not an overlay HUD. Static decorative reading, not quest.
    for x,r in ((15.19,.47),(16.43,.39)):
        y=2.15
        polys=[(x+r*cos(i*tau/12),y+r*sin(i*tau/12)) for i in range(12)]
        out.append(prism(polys,-7.10,-6.83,'AT_IRON'))
        add([x-r*.72,x+r*.72],[-6.83,-6.77],[y-r*.72,y+r*.72],'AT_STEEL')
        out.append(printed([x-r*.65,x+r*.65],[-6.77,-6.70],[y-r*.65,y+r*.65],'VII_SVC_DIAL',(192,192)))
        # Short flanged feeds lead to the already-existing horizontal rail.
        add([x-.11,x+.11],[-7.10,-6.86],[1.36,y-r*.8],'AT_RAIL')
        add([x-.19,x+.19],[-7.12,-6.84],[1.40,1.56],'AT_BRASS')
    # Single repair slip demonstrates the station's maintenance history.
    out.append(printed([10.96,11.38],[-7.17,-7.06],[1.96,2.49],'VII_SVC_TAG',(160,192)))
    add([11.08,11.27],[-7.09,-7.02],[2.46,2.53],'AT_BRASS')
    # Local hooded task light, over instrument bank rather than every wall.
    add([12.53,13.20],[-7.08,-6.73],[2.74,2.84],'AT_IRON')
    add([12.60,13.14],[-6.78,-6.64],[2.64,2.75],'AT_LIGHT')
    for x in (12.57,12.86,13.16):add([x-.045,x+.045],[-6.80,-6.60],[2.61,2.77],'AT_RIB')
    # The fixture has a narrow shield, extending into the view only above
    # player height. No new solid obstruction and no new interaction object.
    add([12.46,13.27],[-7.06,-6.59],[2.81,2.91],'AT_STEEL')

    # The existing native C++ steam emitter is at (599,126,42), i.e.
    # x=16.64, z=-3.50, y=1.17. Give that existing bounded VFX a physical
    # source connected to the supply bank. No new runtime or emitter.
    add([16.58,17.22],[-3.63,-3.37],[.54,.75],'AT_IRON')
    add([16.89,17.09],[-3.72,-3.28],[.48,.81],'AT_STEEL')
    add([16.46,16.79],[-3.67,-3.33],[.52,.82],'AT_IRON')
    add([16.50,16.78],[-3.64,-3.36],[.81,1.08],'AT_IRON')
    add([16.44,16.84],[-3.69,-3.31],[1.04,1.13],'AT_BRASS')
    add([16.51,16.77],[-3.62,-3.38],[1.12,1.15],'AT_GRATE')


def lighting(lights,spots):
    lights.extend([(12.85,-6.62,2.59,'255 182 91',105),
                   (15.82,-6.57,2.2,'86 182 206',125),
                   (11.82,-5.56,3.8,'128 179 208',100)])
    spots.extend([((12.85,-6.40,2.70),(12.85,-6.83,1.87),'255 213 155',1100),
                  ((15.82,-5.91,3.10),(15.82,-6.83,1.76),'80 168 208',900)])

"""The public records gallery: native visual-only civic archive fittings.

Existing CC0 GothicCabinet_01 MDLs remain at their verified positions; the
new BSP dressing gives them a readable architectural setting and real light.
No story action, pickup, renderer slot or physical body hull is introduced.
"""
from pathlib import Path
from math import cos,sin,tau
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
from build_atrium import brush,arch
from shift_atmosphere import printed, FONT, INK
from shift_service_atmosphere import worn_edges

SERIF='DejaVuSerif-Bold.ttf'


def substrate(material_dir: Path, size: tuple[int,int], material: str, tint, mix=.60):
    # The source material was already verified by build_shift_vii against its manifest.
    raw=Image.open(material_dir/(material+'.tga')).convert('RGB').resize(size,Image.Resampling.LANCZOS)
    raw=ImageEnhance.Contrast(raw).enhance(.88)
    return Image.blend(raw,Image.new('RGB',size,tint),mix)


def archive_header(material_dir):
    im=substrate(material_dir,(512,128),'AT_ARCHIVE',(30,37,35),.72);d=ImageDraw.Draw(im)
    d.rectangle((3,3,508,124),outline='#a0804d',width=3)
    d.rectangle((10,10,501,117),outline='#67583c',width=2)
    d.rectangle((16,16,495,111),fill='#242b28')
    # A restrained original pointed-arch and quatrefoil motif, not a copied emblem.
    for cx in (38,474):
        d.line([(cx-12,44),(cx-12,33),(cx,21),(cx+12,33),(cx+12,44)],fill='#9d8253',width=2)
        for ang in (0,tau/4,tau/2,tau*3/4):
            x=cx+5*cos(ang);y=101+5*sin(ang)
            d.ellipse((x-5,y-5,x+5,y+5),outline='#8e774d',width=1)
    d.text((256,43),'АРХИВ НАРЯДОВ',font=ImageFont.truetype(SERIF,34),fill='#dfc895',anchor='mm')
    d.line((66,69,446,69),fill='#927a50',width=1)
    d.text((256,92),'ARCHIVUM VII · ОПИСЬ',font=ImageFont.truetype(FONT,24),fill='#b9b08a',anchor='mm')
    for x in (8,503):
        for y in (8,119):d.ellipse((x-3,y-3,x+3,y+3),fill=INK,outline='#b39a69',width=1)
    return worn_edges(im,391,'#68553a',.14)


def index_plate(material_dir,index):
    im=substrate(material_dir,(128,64),'AT_BRASS',(99,79,47),.64);d=ImageDraw.Draw(im)
    d.rectangle((3,3,124,60),outline='#aa935e',width=2)
    d.rectangle((9,9,119,55),fill='#332d22')
    d.text((64,23),'VII',font=ImageFont.truetype(SERIF,16),fill='#d5bd85',anchor='mm')
    d.text((64,43),('I','II','III','IV','V')[index],font=ImageFont.truetype(FONT,19),fill='#e8d39e',anchor='mm')
    for x in (6,121):d.ellipse((x-2,30,x+2,34),fill=INK,outline='#af9561')
    return worn_edges(im,392+index,'#5d4c35',.09)


def docket(material_dir):
    im=substrate(material_dir,(160,192),'AT_ARCHIVE',(27,34,32),.75);d=ImageDraw.Draw(im)
    # One attached non-interactive shelf register, a trace of routine work.
    d.rectangle((18,10,147,180),fill='#1d211e')
    d.rectangle((13,6,141,174),fill='#c0a376',outline='#69543a',width=2)
    d.ellipse((71,12,83,24),outline='#342e20',fill='#332f26')
    d.text((77,40),'ОПИСЬ VII',font=ImageFont.truetype(FONT,19),fill='#493924',anchor='mm')
    d.line((24,57,131,57),fill='#745d40',width=2)
    for i in range(7):
        y=67+i*12
        d.line((28,y,115-i%3*13,y),fill='#886f4e',width=1)
        d.rectangle((120,y-3,126,y+3),outline='#60533a')
        if i not in (2,5):d.line((120,y,123,y+2,128,y-4),fill='#5b3827',width=1)
    d.ellipse((85,139,130,165),outline='#862a20',width=2)
    d.text((107,151),'VII',font=ImageFont.truetype(SERIF,13),fill='#862a20',anchor='mm')
    return worn_edges(im,399,'#69543a',.11)


def materials(material_dir):
    out={'VII_ARC_HEAD':archive_header(material_dir),'VII_ARC_DOCK':docket(material_dir)}
    out.update({f'VII_ARC_{i+1}':index_plate(material_dir,i) for i in range(5)})
    return out


def detail(out):
    def add(x,z,y,m):out.append(brush(x,z,y,m))
    # Existing north records bank is x=-16.5..-8.4 with upper shelf y=6.42.
    # Header centered across the middle bays, above—not covering—the shelf lights.
    add([-13.91,-10.69],[-7.26,-7.03],[6.42,7.14],'AT_IRON')
    add([-13.99,-10.61],[-7.18,-6.98],[6.37,6.52],'AT_BRASS')
    add([-13.99,-10.61],[-7.18,-6.98],[7.08,7.23],'AT_BRASS')
    for x in (-13.90,-10.70):add([x-.10,x+.10],[-7.17,-6.97],[6.49,7.12],'AT_RIB')
    out.append(printed([-13.78,-10.82],[-7.03,-6.94],[6.49,7.09],'VII_ARC_HEAD',(512,128)))
    # Two flanking pointed arches visibly support the existing cabinet crowns.
    # A stone outer band and fine brass inner relief; pure decorative geometry.
    for x,w in ((-16.5,.80),(-8.40,.64)):
        profile=[(x-w,6.49),(x-w*.77,6.81),(x,7.19),(x+w*.77,6.81),(x+w,6.49)]
        out.extend(arch(-7.07,profile,.12,.19,'AT_MEDIEVAL'))
        out.extend(arch(-6.94,profile,.045,.08,'AT_BRASS'))
        for s in (-1,1):add([x+s*w-.10,x+s*w+.10],[-7.20,-6.98],[6.40,6.53],'AT_MARBLE')
    # Brass inventory tags at the tops of the five existing record bays.
    # Static identifiers only. No new use action or highlighted interactivity.
    for i,x in enumerate((-16.5,-14.4,-12.3,-10.2,-8.4),1):
        add([x-.36,x+.36],[-7.12,-6.98],[5.91,6.17],'AT_IRON')
        out.append(printed([x-.31,x+.31],[-6.98,-6.91],[5.96,6.13],f'VII_ARC_{i}',(128,64)))
        add([x-.39,x+.39],[-7.14,-6.97],[6.13,6.20],'AT_BRASS')
    # A register clipped to an existing shelf upright, not a collectible.
    add([-13.25,-12.83],[-7.12,-7.00],[4.36,5.02],'AT_IRON')
    out.append(printed([-13.20,-12.88],[-7.00,-6.93],[4.40,4.96],'VII_ARC_DOCK',(160,192)))
    add([-13.17,-12.90],[-7.05,-6.90],[4.93,5.00],'AT_BRASS')
    # Warm lamps give the already-existing actual Poly Haven cabinets a
    # focal vertical shape. They are wall-mounted rather than on the deck.
    for z in (-4.80,-1.60):
        add([-17.30,-17.05],[z-.32,z+.32],[5.48,5.67],'AT_IRON')
        add([-17.08,-16.93],[z-.26,z+.26],[5.35,5.49],'AT_LIGHT')
        for dz in (-.24,0,.24):add([-17.12,-16.88],[z+dz-.045,z+dz+.045],[5.31,5.52],'AT_RIB')
        add([-17.34,-16.90],[z-.38,z+.38],[5.64,5.76],'AT_STEEL')
    # Real existing upper archive C++ steam emitter at native (-603,-36,132)
    # is x=-16.75, z=1.0, y=3.67. Give it a small pipe attached to outer wall.
    # The staircase is x=-16.4..-13.4, so this is entirely outside its corridor.
    add([-17.30,-16.65],[.87,1.13],[3.17,3.38],'AT_IRON')
    add([-17.13,-16.93],[.78,1.22],[3.11,3.44],'AT_STEEL')
    add([-16.94,-16.58],[.82,1.18],[3.16,3.47],'AT_IRON')
    add([-16.90,-16.60],[.85,1.15],[3.46,3.60],'AT_IRON')
    add([-16.97,-16.53],[.78,1.22],[3.55,3.64],'AT_BRASS')
    add([-16.90,-16.60],[.84,1.16],[3.63,3.66],'AT_GRATE')


def lighting(lights,spots):
    # Warm, localized record-work light; leave the cooler corridor cue intact.
    lights.extend([(-12.28,-6.66,6.88,'255 184 90',175),
                   (-15.8,-6.7,5.72,'228 170 96',125),
                   (-8.7,-6.7,5.72,'220 163 92',105),
                   (-16.82,-4.8,5.25,'255 186 92',115),
                   (-16.82,-1.6,5.25,'255 186 92',115)])
    spots.extend([((-12.28,-6.49,6.93),(-12.28,-6.96,5.80),'255 204 128',1550),
                  ((-16.72,-4.8,5.42),(-17.05,-4.8,3.65),'255 202 132',950),
                  ((-16.72,-1.6,5.42),(-17.05,-1.6,3.65),'255 202 132',950)])

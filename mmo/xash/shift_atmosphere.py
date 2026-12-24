"""Shift VII intake. Original brushed enamel, inlaid deck and counter relief.
All lettering lives in the BSP. Dimensions below use the layout's metres.
"""
from math import cos, sin, tau
import random
from struct import pack
from PIL import Image, ImageDraw, ImageFont
from build_atrium import brush, prism, arch
from build_map import point

# Keep single-use art independent of the external PBR material pack.
FONT = 'DejaVuSans-Bold.ttf'
INK = '#151d20'
BONE = '#fff1cb'
BRONZE = '#c39152'


def enamel(right):
    paper = Image.new('RGB', (384, 96), INK)
    pen = ImageDraw.Draw(paper)
    edge = '#8bf3ef' if right else '#ffc971'
    pen.rectangle((3, 3, 380, 92), outline=BRONZE, width=3)
    pen.rectangle((9, 9, 374, 86), outline='#745635')
    pen.rectangle((14, 14, 369, 81), fill='#10404a' if right else '#65271d')
    for x in (8, 375):
        for y in (8, 87):
            pen.ellipse((x-3, y-3, x+3, y+3), fill=INK, outline=BRONZE)
    arrow = [(25,48),(54,22),(54,37),(86,37),(86,59),(54,59),(54,74)]
    pen.polygon([(383-x if right else x, y) for x,y in arrow], edge)
    pen.text((154 if right else 232, 46), 'ПАНЕЛЬ' if right else 'АРХИВ',
             font=ImageFont.truetype(FONT, 51), fill=BONE, anchor='mm')
    return age(paper, 7+right)


def age(surface, seed):
    rng = random.Random(seed)
    pen = ImageDraw.Draw(surface)
    w, h = surface.size
    for _ in range(w*h//34):
        x, y = rng.randrange(w), rng.randrange(h)
        pen.line((x,y,x+rng.choice([0,0,1,2]),y),rng.choice([INK,'#928476','#533929']))
    return surface


def deck():
    surface = Image.new('RGB',(64,256),'#262929')
    pen = ImageDraw.Draw(surface)
    for x in (4,59):
        pen.line((x,0,x,255),'#9d7347',3)
    pen.rectangle((13,0,50,255),fill='#513024')
    for y in (12,38,64):
        pen.line([(16,y+18),(32,y),(47,y+18)],'#edbd70',7)
    pen.text((32,137),'VII',font=ImageFont.truetype(FONT,28),fill='#f2d594',anchor='mm')
    for y in range(178,240,8):
        pen.rectangle((20,y,44,y+2),fill='#171d1d')
    for x in (9,54):
        for y in (6,249):
            pen.ellipse((x-2,y-2,x+2,y+2), fill='#bba278')
    return age(surface, 52)


def petition():
    # The same serial appears twice. A clerk has cancelled one slip.
    surface = Image.new('RGB',(128,192),'#2d2420')
    pen = ImageDraw.Draw(surface)
    for i, (x,y) in enumerate(((9,11),(26,48),(12,92))):
        pen.rectangle((x+3,y+5,x+91,y+88), fill='#120f0d')
        pen.rectangle((x,y,x+88,y+83), fill=('#aa8452','#c69759','#dfc396')[i])
        pen.rectangle((x+3,y+3,x+85,y+80),outline='#86613e')
        pen.text((x+44,y+19),'0741' if i else '0740',font=ImageFont.truetype(FONT,21),fill=INK,anchor='mm')
        for j in range(4):
            pen.line((x+9,y+33+j*6,x+67-5*(j%3),y+33+j*6),'#86634b',2)
        pen.ellipse((x+51,y+49,x+77,y+75),outline='#932714',width=4)
        if i==2:
            pen.line((x+7,y+49,x+80,y+10),'#a12c15',5)
        pen.ellipse((x+41,y+1,x+47,y+7),fill=INK)
    return age(surface, 63)


def materials():
    return {'VII_STACK': enamel(False), 'VII_LINE': enamel(True),
            'VII_INLAY': deck(), 'VII_SLIPS': petition()}


def wad_texture(name, image):
    # Native WAD3 stores four indexed mip levels with one shared palette.
    w, h = image.size
    assert w%16 == h%16 == 0
    base = image.quantize(colors=256)
    levels = [base.tobytes()]
    for i in (1,2,3):
        mip = image.resize((w>>i,h>>i),Image.Resampling.LANCZOS)
        levels.append(mip.quantize(palette=base,dither=Image.Dither.NONE).tobytes())
    offsets = [40 + sum(map(len, levels[:i])) for i in range(4)]
    return (pack('<16s6I',name.encode(),w,h,*offsets)+b''.join(levels)+
            pack('<H',256)+bytes(base.getpalette()).ljust(768,b'\0')+b'\0\0')


def printed(x, z, y, name, size, floor=False):
    """Fit the entire print to one face using the snapped native vertices."""
    lines = brush(x,z,y,'AT_IRON').splitlines()
    u, v, top = point(x[0],z[0],y[1])
    end, back, bottom = point(x[1],z[1],y[0])
    sx = (end-u)/size[0]
    sy = ((v-back) if floor else (top-bottom))/size[1]
    row = 6 if floor else 3  # top or south face, see build_map.box
    t = v if floor else top
    lines[row] = lines[row].split(' AT_IRON')[0]+f' {name} {-u/sx:.6f} {t/sy:.6f} 0 {sx:.6f} {sy:.6f}'
    return '\n'.join(lines)


def inlay(world):
    # The stripes replace the deck at y=0. No extra lip or coincident planes.
    for a,b in ((-6.2,-1.7),(-1.25,1.25),(1.7,6.2)):
        world.append(brush([a,b],[6.3,29],[-1,0],'AT_GRATE'))
    for x in ([-1.7,-1.25],[1.25,1.7]):
        for i in range(12):
            z = 6.3 + i*1.9
            world.append(printed(x,[z,min(z+1.9,29)],[-1,0],'VII_INLAY',(64,256),True))


def intake(detail):
    def add(x,z,y,material):
        detail.append(brush(x,z,y,material))

    # An illuminated extraction wheel behind the six real blades. Use
    # their original plane offsets so the moving viewpoint reveals depth.
    wheel = [(2.36*cos(i*tau/12),9.05+2.36*sin(i*tau/12)) for i in range(12)]
    detail.append(prism(wheel,-7.82,-7.62,'AT_COOL'))
    for side in (-1,1):
        def span(a,b):
            return sorted((side*a,side*b))

        lamp = 'AT_LIGHT' if side < 0 else 'AT_COOL'
        name = 'VII_STACK' if side < 0 else 'VII_LINE'
        # Hang signs from the transfer bridge just before both openings.
        # Leave the central 5.2m clear and the underside at 3.35m.
        for x in (2.96,5.25):
            add(span(x-.055,x+.055),[10.31,10.48],[4.12,6.09],'AT_RAIL')
            add(span(x-.12,x+.12),[10.26,10.57],[4.10,4.38],'AT_BRASS')
        add(span(2.6,5.64),[10.25,10.56],[3.35,4.22],'AT_RIB')
        detail.append(printed(span(2.66,5.58),[10.56,10.64],[3.42,4.15],name,(384,96)))
        add(span(2.66,5.58),[10.48,10.86],[4.15,4.26],'AT_BRASS')
        add(span(2.8,5.44),[10.64,10.83],[4.08,4.15],lamp)
        add(span(2.88,5.36),[10.32,10.48],[3.28,3.35],lamp)

        # The pressure pipes terminate in pointed steel knees above the queue.
        for z in (17.35, 6.05):
            path = [(side*x,h) for x,h in ((5.76,3.72),(5.38,4.47),(4.5,5.31),(3.18,5.85))]
            if side > 0:
                path.reverse()
            detail.extend(arch(z,path,.28,.38,'AT_IRON'))
            detail.extend(arch(z+.24,path,.085,.12,'AT_BRASS'))
            add(span(3.12,3.28),[z-.14,z+.14],[5.86,8.05],'AT_RAIL')
            add(span(5.58,6.84),[z-.25,z+.25],[3.65,3.96],'AT_RIB')
            add(span(5.63,6.06),[z-.16,z+.16],[3.52,3.65],lamp)

        # Counter uprights carry brass guards, amber cage lamps and three
        # layers of punched slips. Stay within the width of the actual desk.
        add(span(2.16,2.34),[.21,.34],[1.33,3.45],'AT_LIGHT')
        for h in (1.29,1.79,2.33,2.9,3.4):
            add(span(2.08,2.4),[.19,.39],[h,h+.08],'AT_IRON')
        add(span(2.21,2.28),[.34,.40],[1.29,3.48],'AT_BRASS')
        add(span(1.33,2.12),[.2,.26],[.08,.96],'AT_RIB')
        detail.append(printed(span(1.45,2.01),[.26,.30],[.11,.93],'VII_SLIPS',(128,192)))
        add(span(1.28,2.4),[.19,.33],[.95,1.03],'AT_BRASS')
        add(span(.35,2.06),[.03,.22],[3.52,3.62],'AT_LIGHT')

        # Vertical glazed slits inside the existing upper masonry reveals.
        for u in (4.38,5.38):
            add(span(u-.19,u+.19),[-7.63,-7.49],[8.36,9.79],lamp)
            for y in (8.53,9.03,9.53):
                add(span(u-.23,u+.23),[-7.5,-7.41],[y,y+.08],'AT_IRON')


def lighting(lights, spots):
    # X, longitudinal Z, height. Keep the existing task lamps off-axis.
    for side, color in ((-1,'255 103 29'),(1,'32 205 255')):
        lights.extend([
            (side*4.12,11.38,3.84,color,185),
            (side*6.28,8.45,2.54,color,380),
            (side*5.25,17.42,3.32,color,195),
            (side*5.13,5.86,3.15,color,180),
            (side*2.08,.79,2.02,'255 154 52',145),
        ])
        spots.extend([
            ((side*4.11,10.34,3.17),(side*6.75,8.95,0),color,2150),
            ((side*5.72,17.3,3.43),(side*3.1,18.75,0),color,1400),
            ((side*5.74,5.92,3.4),(side*3.75,3.7,0),color,920),
        ])
    lights.extend([(0,-5.7,9.65,'47 196 255',625),
                   (0,1.16,2.57,'255 209 131',245),
                   (0,18.4,6.74,'78 151 230',330)])
    spots.extend([((0,3.1,4.89),(0,1.16,0),'255 219 147',3400),
                  ((-2.25,7.15,5.6),(1.6,1.37,0),'248 149 64',1850)])

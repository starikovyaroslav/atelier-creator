"""Original monumental civic/industrial atmosphere for the existing ration hall.

Two readable visual hierarchies: a rear wall of civic duty and functional
distribution equipment around the real threshold, plus a physically grounded
thermal conduit on the same left wall as the existing steam emitter. This
is a wall-integrated non-collision art layer, not a second map or story path.
"""
from math import cos,sin,tau
from PIL import Image,ImageDraw,ImageFont
from build_atrium import brush,arch,prism
from shift_atmosphere import printed,FONT,INK
from shift_service_atmosphere import worn_edges
from shift_archive_atmosphere import substrate,SERIF
from shift_ration_atmosphere import east_print


def oath_panel(md):
    im=substrate(md,(512,512),'AT_ARCHIVE',(38,38,28),.60);d=ImageDraw.Draw(im)
    d.rectangle((6,6,505,505),outline='#a48956',width=4)
    d.rectangle((18,18,493,493),outline='#67583c',width=2)
    d.rectangle((27,27,484,484),fill='#282d27',outline='#7c6a48',width=2)
    # Original civic device: grain rising through a gear. No franchise
    # insignia or copied imagery. A ritualized emblem of quota distribution.
    cx,cy=256,173
    for i in range(12):
        ang=i*tau/12
        poly=[]
        for rr,da in ((107,-.075),(129,-.075),(129,.075),(107,.075)):
            poly.append((cx+cos(ang+da)*rr,cy+sin(ang+da)*rr))
        d.polygon(poly,fill='#8b7447',outline='#bea16b')
    d.ellipse((cx-111,cy-111,cx+111,cy+111),fill='#907b4a',outline='#c7a86c',width=4)
    d.ellipse((cx-91,cy-91,cx+91,cy+91),fill='#29362f',outline='#5f4e34',width=4)
    for k in (-1,0,1):
        x=cx+k*40
        d.line((x,cy+64,x,cy-55+abs(k)*15),fill='#bc9d62',width=5)
        for j in range(5):
            y=cy+35-j*17;w=13-abs(k)
            d.polygon([(x,y),(x-w-5,y-9),(x-w,y-16),(x,y-8)],fill='#9d814a')
            d.polygon([(x,y-7),(x+w+5,y-16),(x+w,y-23),(x,y-15)],fill='#c0a266')
    d.text((256,302),'VII',font=ImageFont.truetype(SERIF,44),fill='#e1ca95',anchor='mm')
    d.line((80,334,432,334),fill='#967f52',width=2)
    d.text((256,370),'ДОЛГ ТРУДА',font=ImageFont.truetype(SERIF,44),fill='#e4c990',anchor='mm')
    d.text((256,416),'МЕРА ПАЙКА',font=ImageFont.truetype(FONT,42),fill='#b9c9b0',anchor='mm')
    d.text((256,458),'СМЕНА · СЕКТОР VII',font=ImageFont.truetype(FONT,22),fill='#a99975',anchor='mm')
    for x in (11,500):
        for y in (11,500):d.ellipse((x-4,y-4,x+4,y+4),fill=INK,outline='#b19a67')
    return worn_edges(im,601,'#705a43',.12)


def record_panel(md):
    im=substrate(md,(384,256),'AT_MEDIEVAL',(51,43,29),.50);d=ImageDraw.Draw(im)
    d.rectangle((9,9,374,246),outline='#ab9158',width=4)
    d.rectangle((19,19,364,236),fill='#2d3025',outline='#786846',width=2)
    d.text((192,48),'РАСПРЕДЕЛЕНИЕ',font=ImageFont.truetype(SERIF,30),fill='#dcc291',anchor='mm')
    d.line((43,76,341,76),fill='#94774e',width=2)
    for i,(tag,label) in enumerate((('I','УЧЁТ'),('II','ВЫДАЧА'),('III','ВОЗВРАТ'))):
        yy=100+i*43
        d.rectangle((41,yy-15,103,yy+15),outline='#8b7550',width=2)
        d.text((72,yy),tag,font=ImageFont.truetype(SERIF,20),fill='#cbb27f',anchor='mm')
        d.text((128,yy),label,font=ImageFont.truetype(FONT,24),fill='#cabd9c',anchor='lm')
    return worn_edges(im,602,'#6b5540',.11)


def distribution_plate(md):
    im=substrate(md,(512,192),'AT_SERVICE',(29,43,42),.52);d=ImageDraw.Draw(im)
    d.rectangle((5,5,506,185),outline='#9b8455',width=3)
    d.rectangle((16,16,495,174),fill='#233d3b',outline='#6c7562',width=2)
    d.text((256,42),'МАГИСТРАЛЬ ПОДАЧИ',font=ImageFont.truetype(FONT,31),fill='#d5dfc2',anchor='mm')
    d.text((256,76),'СЕКТОР VII · РАСПРЕДЕЛЕНИЕ',font=ImageFont.truetype(SERIF,22),fill='#c1b68d',anchor='mm')
    d.line((64,96,448,96),fill='#9b8659',width=2)
    for i in range(3):
        x=112+i*144;d.rectangle((x-40,114,x+40,158),outline='#789584',width=2)
        d.text((x,136),('A','B','C')[i],font=ImageFont.truetype(SERIF,25),fill='#bdcebd',anchor='mm')
        if i<2:d.line((x+40,136,x+104,136),fill='#a18b5d',width=2)
    return worn_edges(im,603,'#695742',.10)


def duct_plate(md):
    im=substrate(md,(320,128),'AT_IRON',(28,41,38),.62);d=ImageDraw.Draw(im)
    d.rectangle((5,5,314,122),outline='#a9915d',width=3)
    d.rectangle((14,14,305,113),fill='#25312d',outline='#6c6d55',width=2)
    d.text((160,37),'ТЕПЛОВАЯ МАГИСТРАЛЬ',font=ImageFont.truetype(FONT,21),fill='#dbc79a',anchor='mm')
    d.text((160,67),'КОНТУР III · VII',font=ImageFont.truetype(SERIF,21),fill='#b9c4aa',anchor='mm')
    d.line((52,85,268,85),fill='#867348',width=2)
    d.text((160,100),'ОБСЛУЖИВАНИЕ',font=ImageFont.truetype(FONT,17),fill='#bd9973',anchor='mm')
    return worn_edges(im,604,'#6e5842',.09)


def materials(md):
    return {'VII_HALL_OATH':oath_panel(md),'VII_HALL_REC':record_panel(md),
            'VII_HALL_FLOW':distribution_plate(md),'VII_HALL_DUCT':duct_plate(md)}


def detail(out):
    def B(x,z,y,m):out.append(brush(x,z,y,m))
    def P(x,z,y,m,size):out.append(printed(x,z,y,m,size))
    # Rear wall is native z=-28. All new architectural mounting surfaces
    # remain beside/on the original sealed wall, not in the path to z=-25.
    # Left civic niche, anchored to stone; high scale visible from the
    # distribution counter without making a fake usable door.
    cx=-7.65
    B([-10.75,-4.65],[-27.99,-27.72],[.18,8.75],'AT_MEDIEVAL')
    B([-10.65,-4.72],[-27.74,-27.61],[.16,.54],'AT_STEEL')
    B([-10.58,-4.79],[-27.74,-27.62],[.54,.70],'AT_BRASS')
    for x in (-10.40,-4.90):
        B([x-.20,x+.20],[-27.76,-27.61],[.70,7.35],'AT_RIB')
        B([x-.32,x+.32],[-27.78,-27.59],[.72,1.08],'AT_IRON')
        for y in (1.10,4.32,6.70):
            B([x-.27,x+.27],[-27.73,-27.58],[y,y+.15],'AT_BRASS')
    # Tall asymmetric civic register: warm, readable individual panel.
    B([-9.91,-5.40],[-27.77,-27.66],[1.08,6.72],'AT_IRON')
    P([-9.64,-5.66],[-27.67,-27.58],[2.12,6.18],'VII_HALL_OATH',(512,512))
    P([-9.30,-6.00],[-27.65,-27.55],[.95,2.01],'VII_HALL_REC',(384,256))
    for y in (2.03,6.23):
        B([-9.92,-5.39],[-27.71,-27.53],[y,y+.12],'AT_BRASS')
    profile=[(-10.40,6.75),(-10.00,7.62),(-9.24,8.32),(-8.45,8.81),(cx,9.17),(-6.85,8.81),(-6.07,8.32),(-5.30,7.62),(-4.90,6.75)]
    out.extend(arch(-27.73,profile,.27,.25,'AT_MEDIEVAL'))
    out.extend(arch(-27.61,profile,.10,.10,'AT_BRASS'))
    # A true bronze ring caps the niche. Since mounted high, subtle
    # radial relief catches warm baked light as player approaches.
    cy=7.20
    for k in range(12):
        a,b=k*tau/12,(k+1)*tau/12
        for r0,r1,mat in ((.81,1.09,'AT_BRASS'),(.67,.81,'AT_IRON')):
            poly=[(cx+cos(a)*r1,cy+sin(a)*r1),(cx+cos(b)*r1,cy+sin(b)*r1),(cx+cos(b)*r0,cy+sin(b)*r0),(cx+cos(a)*r0,cy+sin(a)*r0)]
            out.append(prism(poly,-27.73,-27.57,mat))
    for x in (-9.95,-5.35):
        B([x-.10,x+.10],[-27.65,-27.57],[3.18,5.30],'AT_LIGHT')
        for y in (3.17,4.20,5.30):
            B([x-.20,x+.20],[-27.72,-27.53],[y,y+.12],'AT_IRON')
    # Right-hand utility bank mirrors only the supporting scale. It is
    # a visibly different, practical distribution manifold, not a second
    # shrine or an interactable door.
    B([4.68,10.72],[-27.99,-27.71],[.18,8.55],'AT_IRON')
    B([4.72,10.68],[-27.75,-27.62],[.19,.55],'AT_STEEL')
    for x in (5.00,10.40):
        B([x-.20,x+.20],[-27.76,-27.59],[.54,8.32],'AT_RIB')
        for y in (1.04,5.05,7.95):
            B([x-.28,x+.28],[-27.74,-27.54],[y,y+.14],'AT_BRASS')
    P([5.35,10.05],[-27.70,-27.57],[5.98,7.58],'VII_HALL_FLOW',(512,192))
    # Large steel louver bank, while real cargo cages remain unchanged
    # in the adjacent bay. Shadow gaps and shape make machinery read.
    for j,x in enumerate((5.95,7.72,9.49)):
        B([x-.63,x+.63],[-27.76,-27.66],[1.16,5.70],'AT_SERVICE')
        B([x-.50,x+.50],[-27.66,-27.59],[1.38,4.25],'AT_GRATE')
        for y in (1.55,2.03,2.51,2.99,3.47,3.95):
            B([x-.52,x+.52],[-27.60,-27.54],[y,y+.12],'AT_STEEL')
        for xx in (x-.52,x+.52):B([xx-.055,xx+.055],[-27.67,-27.53],[1.20,5.52],'AT_RAIL')
        B([x-.35,x+.35],[-27.67,-27.56],[4.53,5.39],'AT_IRON')
        if j==1:B([x-.09,x+.09],[-27.57,-27.50],[4.72,5.22],'AT_COOL')
        else:
            for y in (4.72,5.03):B([x-.27,x+.27],[-27.58,-27.49],[y,y+.10],'AT_BRASS')
    for y in (.70,5.77,7.80):
        B([5.20,10.20],[-27.74,-27.53],[y,y+.15],'AT_STEEL')
    # Connecting high thermal ducts: they sit against actual left wall,
    # above the existing R3 heat exchanger at x=-17.4 and z=-19.
    # Form follows function: two supply pipes rise out of real assembly,
    # a large manifold connects to visible high service trunk.
    B([-17.98,-17.48],[-21.45,-17.79],[4.32,8.67],'AT_IRON')
    for z in (-20.88,-18.34):
        B([-17.56,-17.30],[z-.22,z+.22],[4.32,7.62],'AT_STEEL')
        for y in (4.48,5.70,6.92,7.51):
            B([-17.63,-17.25],[z-.32,z+.32],[y,y+.14],'AT_BRASS')
    B([-17.60,-17.28],[-21.18,-18.03],[7.54,8.10],'AT_STEEL')
    for z in (-21.17,-19.58,-18.04):
        B([-17.66,-17.21],[z-.14,z+.14],[7.48,8.15],'AT_RIB')
    B([-17.70,-17.31],[-19.83,-19.32],[8.04,10.10],'AT_RIB')
    B([-17.67,-17.27],[-22.15,-17.40],[9.90,10.40],'AT_STEEL')
    for z in (-21.84,-17.75):
        B([-17.74,-17.20],[z-.16,z+.16],[9.84,10.45],'AT_BRASS')
    out.append(east_print([-17.48,-17.34],[-20.67,-18.48],[6.02,6.86],'VII_HALL_DUCT',(320,128)))
    # Recessed monitoring strips tie the current industrial object and
    # its upper thermal service together. No new apparent pickups.
    for z in (-21.12,-18.08):
        B([-17.45,-17.31],[z-.12,z+.12],[8.25,9.48],'AT_COOL')
        for y in (8.25,8.90,9.48):B([-17.5,-17.26],[z-.18,z+.18],[y,y+.10],'AT_STEEL')


def lighting(lights,spots):
    # Point and spot budget localized to visual endpoints, not global fill.
    # Existing quest and emitter lighting stays exact.
    lights.extend([(-7.65,-26.80,3.60,'255 196 119',245),
                   (-7.68,-27.18,7.45,'236 172 91',185),
                   (7.72,-26.88,4.15,'132 185 190',190),
                   (7.72,-27.04,7.10,'114 178 185',145),
                   (-16.72,-19.60,6.5,'108 174 186',160),
                   (-16.86,-19.65,9.5,'152 196 190',95)])
    spots.extend([((-7.70,-25.90,5.35),(-7.65,-27.62,3.85),'255 205 136',2050),
                  ((-7.65,-26.26,8.80),(-7.65,-27.60,7.13),'250 177 98',1350),
                  ((7.72,-25.98,6.8),(7.72,-27.58,3.85),'137 204 205',1650),
                  ((-15.92,-19.30,8.4),(-17.40,-19.60,5.65),'115 190 205',1450)])

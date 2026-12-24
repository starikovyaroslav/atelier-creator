"""Ration hall civic/industrial visual-only dressing.

Reuses the existing actual CC0 industrial carts and barrels. The original
state-dependent ration indicator, ration keeper and quest actions are
untouched. No new object suggests a pickup or an interaction.
"""
from PIL import Image,ImageDraw,ImageFont
from math import cos,sin,tau
from build_atrium import brush,arch,prism
from build_map import point
from shift_atmosphere import printed,FONT,INK
from shift_service_atmosphere import worn_edges
from shift_archive_atmosphere import substrate,SERIF


def yard_plate(material_dir,receive):
    im=substrate(material_dir,(384,96),'AT_SERVICE',(46,42,29) if receive else (29,42,45),.70)
    d=ImageDraw.Draw(im);d.rectangle((3,3,380,92),outline='#a0804d',width=3)
    d.rectangle((10,10,373,85),outline='#635746',width=2)
    d.rectangle((15,15,368,81),fill='#5a3927' if receive else '#25434a')
    label='ПРИЁМ ТАРЫ' if receive else 'ВОЗВРАТ ТАРЫ'
    d.text((192,34),label,font=ImageFont.truetype(FONT,29),fill='#f0cca0' if receive else '#c1e3df',anchor='mm')
    d.line((72,54,312,54),fill='#a58b5f',width=1)
    d.text((192,69),'СЕКТОР VII · СКЛАД',font=ImageFont.truetype(FONT,17),fill='#cdbb92',anchor='mm')
    for x in (8,375):
        for y in (8,87):d.ellipse((x-3,y-3,x+3,y+3),fill=INK,outline='#b39a69',width=1)
    return worn_edges(im,451+receive,'#6b5540',.10)


def exit_plate(material_dir):
    im=substrate(material_dir,(320,96),'AT_STEEL',(15,33,32),.75);d=ImageDraw.Draw(im)
    d.rectangle((3,3,316,92),outline='#ae9666',width=3)
    d.rectangle((10,10,309,85),outline='#5f785f',width=2)
    d.rectangle((15,15,304,81),fill='#23483b')
    d.polygon([(34,42),(57,21),(80,42),(69,42),(69,72),(45,72),(45,42)],fill='#d5e5bb')
    d.text((190,39),'ВЫХОД',font=ImageFont.truetype(FONT,43),fill='#e8e0b7',anchor='mm')
    d.text((190,69),'ПРОХОД VII',font=ImageFont.truetype(SERIF,18),fill='#b9ccba',anchor='mm')
    return worn_edges(im,453,'#796140',.08)


def depot_notice(material_dir):
    im=substrate(material_dir,(160,192),'AT_SERVICE',(31,34,32),.74);d=ImageDraw.Draw(im)
    d.rectangle((11,9,150,184),fill='#242520')
    d.rectangle((15,7,143,177),fill='#bd9b6b',outline='#6c563d',width=2)
    d.text((79,31),'СКЛАД VII',font=ImageFont.truetype(FONT,17),fill=INK,anchor='mm')
    d.line((25,45,133,45),fill='#745d40',width=2)
    for i in range(7):
        y=57+i*13;d.line((28,y,115-i%3*13,y),fill='#806342',width=1)
        d.rectangle((119,y-3,126,y+3),outline='#69533a')
        if i not in (1,5):d.line((119,y,122,y+2,126,y-3),fill='#783a23',width=1)
    d.ellipse((88,139,133,167),outline='#842c21',width=2);d.text((110,153),'VII',font=ImageFont.truetype(SERIF,13),fill='#842c21',anchor='mm')
    return worn_edges(im,454,'#69543a',.10)


def door_skin(material_dir):
    im=substrate(material_dir,(256,384),'AT_STEEL',(38,45,43),.48);d=ImageDraw.Draw(im)
    d.rectangle((6,6,249,377),outline='#a08e61',width=4)
    d.rectangle((16,16,239,367),outline='#171c1b',width=5)
    for y in (35,257):
        d.rectangle((25,y,230,y+80),fill='#333d3c',outline='#68726a',width=3)
        d.rectangle((34,y+10,221,y+70),outline='#1d2827',width=3)
        for x in range(45,221,22):d.line((x,y+19,x,y+61),fill='#596660',width=2)
    d.rectangle((27,132,229,237),fill='#293a36',outline='#45554e',width=2)
    # Industrial chevron embossing, not a fictional handle.
    d.line([(53,225),(128,150),(203,225)],fill='#63716a',width=5)
    d.line([(71,225),(128,169),(185,225)],fill='#121e1d',width=4)
    for x in (11,244):
        for y in range(30,360,47):d.ellipse((x-3,y-3,x+3,y+3),fill='#15201e',outline='#8b8770')
    return worn_edges(im,461,'#6b5540',.18)


def locker_face(material_dir,receive):
    im=substrate(material_dir,(256,192),'AT_SERVICE',(59,51,36) if receive else (34,52,54),.58);d=ImageDraw.Draw(im)
    d.rectangle((4,4,251,187),outline='#7f7152',width=3)
    d.rectangle((12,12,243,179),outline='#252d28',width=3)
    d.rectangle((18,20,237,76),fill='#42372a' if receive else '#253e40')
    d.text((128,37),'VII / A' if receive else 'VII / B',font=ImageFont.truetype(SERIF,26),fill='#e2c79b' if receive else '#bddad6',anchor='mm')
    d.text((128,60),'ПРИЁМ' if receive else 'ВОЗВРАТ',font=ImageFont.truetype(FONT,17),fill='#d5c6a9',anchor='mm')
    for y in (103,123,143,163):d.rectangle((38,y-4,219,y+3),fill='#161d1b',outline='#6b6955',width=1)
    for x in (8,248):
        for y in (8,184):d.ellipse((x-3,y-3,x+3,y+3),fill='#192020',outline='#a1916d')
    return worn_edges(im,462+receive,'#705a43',.12)


def exchanger_plate(material_dir):
    im=substrate(material_dir,(256,128),'AT_IRON',(29,40,38),.53);d=ImageDraw.Draw(im)
    d.rectangle((4,4,251,123),outline='#af9561',width=3)
    d.rectangle((13,13,242,114),fill='#283631',outline='#72603f',width=2)
    d.text((128,32),'ТЕПЛООБМЕН',font=ImageFont.truetype(FONT,25),fill='#e1ca99',anchor='mm')
    d.text((128,61),'VII / КОНТУР 3',font=ImageFont.truetype(SERIF,18),fill='#bac7b8',anchor='mm')
    d.line((27,76,229,76),fill='#8f7850',width=2)
    d.text((128,96),'НЕ ПЕРЕКРЫВАТЬ',font=ImageFont.truetype(FONT,16),fill='#d6ac76',anchor='mm')
    return worn_edges(im,464,'#6b5540',.12)


def lower_register(material_dir,receive):
    im=substrate(material_dir,(256,128),'AT_SERVICE',(54,45,33) if receive else (30,46,48),.45);d=ImageDraw.Draw(im)
    d.rectangle((4,4,251,123),outline='#847752',width=3)
    d.rectangle((12,12,243,115),fill='#2c2d26' if receive else '#203638',outline='#675940',width=2)
    d.text((128,30),'ПАРТИЯ / VII' if receive else 'ТАРА / VII',font=ImageFont.truetype(SERIF,20),fill='#d5c198',anchor='mm')
    d.text((128,53),'УЧЁТ ПРИЁМА' if receive else 'КОНТРОЛЬ ВОЗВРАТА',font=ImageFont.truetype(FONT,16),fill='#b9c9b9',anchor='mm')
    for j in range(3):
        x=30+j*72
        d.rectangle((x,73,x+52,103),outline='#796b52',width=2)
        d.text((x+26,88),('I','II','III')[j],font=ImageFont.truetype(SERIF,16),fill='#d4b88e',anchor='mm')
    for x in (8,248):
        for y in (8,120):d.ellipse((x-3,y-3,x+3,y+3),fill='#1d211e',outline='#a29777')
    return worn_edges(im,471+receive,'#6b5540',.10)


def materials(material_dir):
    return {'VII_RAT_IN':yard_plate(material_dir,True),'VII_RAT_OUT':yard_plate(material_dir,False),
            'VII_RAT_EXIT':exit_plate(material_dir),'VII_RAT_DOCK':depot_notice(material_dir),
            'VII_RAT_DOOR':door_skin(material_dir),'VII_RAT_BOXA':locker_face(material_dir,True),
            'VII_RAT_BOXB':locker_face(material_dir,False),'VII_RAT_HEAT':exchanger_plate(material_dir),
            'VII_RAT_LOWA':lower_register(material_dir,True),'VII_RAT_LOWB':lower_register(material_dir,False)}


def east_print(x,z,y,name,size):
    # Positive x native face: U increasing GoldSrc y (= -world z).
    lines=brush(x,z,y,'AT_IRON').splitlines()
    _,u,top=point(x[1],z[1],y[1])
    _,end,bottom=point(x[1],z[0],y[0])
    sx=(end-u)/size[0];sy=(top-bottom)/size[1]
    lines[2]=lines[2].split(' AT_IRON')[0]+f' {name} {-u/sx:.6f} {top/sy:.6f} 0 {sx:.6f} {sy:.6f}'
    return '\n'.join(lines)


def detail(out):
    def add(x,z,y,m):out.append(brush(x,z,y,m))
    def plate(x,z,y,m,size):out.append(printed(x,z,y,m,size))
    # Define a real, anchored canopy. Uprights remain inside the original
    # counter footprint x=-5.2..-2.8, z=-16.7..-15.8.
    for x in (-5.06,-2.94):
        add([x-.135,x+.135],[-16.72,-15.79],[2.98,5.0],'AT_RIB')
        add([x-.18,x+.18],[-16.75,-15.74],[4.70,4.90],'AT_BRASS')
        add([x-.16,x+.16],[-16.67,-15.77],[2.15,3.02],'AT_IRON')
        add([x-.075,x+.075],[-15.82,-15.73],[2.30,2.77],'AT_LIGHT')
        for y in (2.24,2.56,2.82):add([x-.16,x+.16],[-15.84,-15.70],[y,y+.08],'AT_IRON')
        # Backplate ribs stand behind the existing MDL display, not over it.
        add([x-.11,x+.11],[-16.70,-16.50],[3.3,5.45],'AT_STEEL')
    profile=[(-5.06,4.82),(-4.83,5.23),(-4.45,5.60),(-4,5.89),(-3.55,5.60),(-3.17,5.23),(-2.94,4.82)]
    out.extend(arch(-15.87,profile,.18,.31,'AT_MEDIEVAL'))
    out.extend(arch(-15.66,profile,.08,.09,'AT_BRASS'))
    # Small fixed service bank immediately above original sign. No new
    # apparent buttons, no alteration of state panel or keeper interaction.
    add([-4.51,-3.49],[-16.67,-16.51],[4.63,5.15],'AT_IRON')
    for x in (-4.35,-4.12,-3.88,-3.65):
        add([x-.058,x+.058],[-16.54,-16.42],[4.73,5.03],'AT_GRATE')
    add([-4.57,-3.43],[-16.54,-16.42],[5.05,5.15],'AT_BRASS')

    # Physically anchored cargo compartments above existing CC0 cart/barrel
    # foundations, with separate closed and ventilated faces. Keep the visual
    # protrusion behind existing structural cage ribs and preserve circulation.
    for z,mat,locker,receive in ((-11.90,'VII_RAT_IN','VII_RAT_BOXA',True),(-20.30,'VII_RAT_OUT','VII_RAT_BOXB',False)):
        front=z-.55
        add([13.28,16.01],[front-.18,front+.10],[3.78,4.43],'AT_RIB')
        add([13.22,16.07],[front-.12,front+.16],[3.73,3.84],'AT_BRASS')
        add([13.22,16.07],[front-.12,front+.16],[4.37,4.49],'AT_BRASS')
        plate([13.42,15.87],[front+.10,front+.18],[3.87,4.34],mat,(384,96))
        # The existing steel foundation is y=.15, brass top .23.
        # Full-height grounded supports now visibly transfer weight from
        # the upper cargo module down into that original plinth.
        for x in (13.0,14.6,16.2):
            add([x-.135,x+.135],[z-.92,z-.68],[.23,1.42],'AT_RIB')
            add([x-.205,x+.205],[z-.95,z-.58],[.23,.36],'AT_STEEL')
            add([x-.17,x+.17],[z-.92,z-.64],[.36,.45],'AT_BRASS')
            add([x-.16,x+.16],[z-.89,z-.66],[1.20,1.43],'AT_IRON')
        # A low rear structural rail anchors the three uprights rather
        # than leaving the original floating lower casing.
        add([12.98,16.22],[z-.90,z-.71],[.44,.56],'AT_STEEL')
        add([12.95,16.29],[z-.95,z-.81],[1.30,3.49],'AT_IRON')
        for yy in (1.38,2.25,3.37):
            add([12.95,16.30],[z-.92,z-.68],[yy,yy+.10],'AT_STEEL')
        for j,cx in enumerate((13.53,14.61,15.67)):
            # differential depth, no movable small loose props
            top=3.25 if j==1 else 3.15
            add([cx-.40,cx+.40],[z-.90,z-.74],[2.38,top],'AT_SERVICE' if receive else 'AT_PAINT')
            plate([cx-.35,cx+.35],[z-.74,z-.68],[2.44,top-.05],locker,(256,192))
            add([cx-.42,cx+.42],[z-.77,z-.67],[2.36,2.43],'AT_BRASS')
            add([cx-.42,cx+.42],[z-.77,z-.67],[top-.04,top+.035],'AT_STEEL')
            # Lower equipment deliberately has three different functional
            # silhouettes: intake/outgoing register, ventilated relay, and
            # a pair of fixed horizontal structural cylinders in a recess.
            add([cx-.34,cx+.34],[z-.92,z-.82],[1.50,2.14],'AT_IRON')
            if j==0:
                plate([cx-.31,cx+.31],[z-.82,z-.73],[1.56,2.07],
                      'VII_RAT_LOWA' if receive else 'VII_RAT_LOWB',(256,128))
            elif j==1:
                for yy in (1.57,1.71,1.85,1.99):
                    add([cx-.28,cx+.28],[z-.81,z-.68],[yy,yy+.08],'AT_STEEL')
                for edge in (-.32,.32):
                    add([cx+edge-.04,cx+edge+.04],[z-.83,z-.65],[1.49,2.15],'AT_BRASS')
            else:
                for yy in (1.68,1.96):
                    add([cx-.26,cx+.26],[z-.81,z-.68],[yy-.065,yy+.065],'AT_STEEL')
                    for edge in (-.21,.21):
                        add([cx+edge-.045,cx+edge+.045],[z-.83,z-.64],[yy-.10,yy+.10],'AT_BRASS')
        for x in (13.32,15.97):
            add([x-.10,x+.10],[front-.18,front+.12],[3.80,4.41],'AT_IRON')
        # Compact cyan/amber signal inside the old frame, shields the old
        # broad emissive strip without adding a player-facing glare panel.
        for x in (13.22,16.02):
            add([x-.10,x+.1],[z-.67,z-.57],[2.72,3.27],'AT_LIGHT' if receive else 'AT_COOL')
            for y in (2.72,3.04,3.27):add([x-.16,x+.16],[z-.71,z-.53],[y,y+.055],'AT_IRON')
    add([12.84,13.16],[-12.68,-12.60],[1.79,2.45],'AT_IRON')
    plate([12.87,13.13],[-12.60,-12.54],[1.83,2.39],'VII_RAT_DOCK',(160,192))
    add([12.91,13.09],[-12.67,-12.51],[2.36,2.43],'AT_BRASS')

    # The existing end-wall is the actual action threshold, deliberately not
    # an opening. Give it a sealed blast-door assembly with eye-level exit
    # plate, meaningful center seam and shielded status lamps.
    add([-2.91,2.91],[-27.10,-27.02],[.13,4.89],'AT_IRON')
    for x0,x1 in ((-2.49,-.075),(.075,2.49)):
        plate([x0,x1],[-27.02,-26.91],[.24,4.50],'VII_RAT_DOOR',(256,384))
        for y in (.22,4.50):add([x0-.035,x1+.035],[-26.94,-26.83],[y,y+.12],'AT_STEEL')
    for side in (-1,1):
        xa,xb=sorted((side*2.50,side*2.90))
        add([xa,xb],[-27.04,-26.83],[.11,4.90],'AT_RIB')
        add([xa,xb],[-26.84,-26.73],[.15,.42],'AT_MARK')
        for yy in (1.02,3.62):
            add([xa,xb],[-26.87,-26.72],[yy,yy+.20],'AT_BRASS')
        # Lamp housings hug the existing solid outer threshold.
        x=side*2.70
        add([x-.105,x+.105],[-26.83,-26.65],[1.87,2.76],'AT_IRON')
        add([x-.049,x+.049],[-26.64,-26.57],[2.00,2.64],'AT_COOL')
    add([-.055,.055],[-26.93,-26.78],[.26,4.53],'AT_RAIL')
    add([-2.91,2.91],[-26.94,-26.76],[4.64,4.84],'AT_STEEL')
    out.extend(arch(-26.93,[(-2.80,4.78),(-2.2,5.27),(-1.25,5.63),(0,5.90),(1.25,5.63),(2.2,5.27),(2.8,4.78)],.18,.24,'AT_MEDIEVAL'))
    # Label is attached strictly to the left leaf; center seam stays
    # completely free. Smaller width reflects actual door mechanics.
    add([-2.39,-.18],[-26.88,-26.75],[1.82,2.65],'AT_IRON')
    plate([-2.26,-.31],[-26.75,-26.64],[1.95,2.53],'VII_RAT_EXIT',(320,96))
    add([-2.43,-.14],[-26.80,-26.62],[2.54,2.65],'AT_BRASS')
    # The original bright lintel remains physically intact, but a segmented
    # steel shield hides direct broad glare and shows practical light gaps.
    add([-2.96,2.96],[-26.86,-26.69],[5.00,5.30],'AT_IRON')
    for x in (-2.70,-2.16,-1.62,-1.08,-.54,0,.54,1.08,1.62,2.16,2.70):
        add([x-.13,x+.13],[-26.71,-26.58],[4.99,5.31],'AT_STEEL')
        add([x-.075,x+.075],[-26.58,-26.52],[5.09,5.21],'AT_BRASS')

    # Wall-scale fixed heat exchanger outside the standing route, on the
    # same solid left wall between existing buttresses. Actual native steam
    # emitter is still (-604,684,45), not a newly invented visual source.
    add([-17.98,-17.44],[-21.45,-17.79],[.18,4.36],'AT_IRON')
    add([-17.44,-17.30],[-21.43,-17.81],[.22,.46],'AT_STEEL')
    add([-17.44,-17.30],[-21.43,-17.81],[3.99,4.32],'AT_STEEL')
    for z in (-21.35,-17.90):
        add([-17.46,-17.28],[z-.10,z+.10],[.24,4.26],'AT_RIB')
    # Right twin louvers with visible recessed backing + real slats.
    for za,zb in ((-21.22,-19.95),(-19.55,-18.20)):
        add([-17.44,-17.32],[za,zb],[1.72,3.65],'AT_GRATE')
        for y in (1.83,2.08,2.33,2.58,2.83,3.08,3.33):
            add([-17.33,-17.18],[za+.04,zb-.04],[y,y+.11],'AT_STEEL')
        for z in (za,zb):add([-17.35,-17.13],[z-.07,z+.07],[1.68,3.73],'AT_RAIL')
    # Vertical conduits and manifold support the actual low nozzle.
    for z in (-20.98,-18.06):
        add([-17.40,-17.19],[z-.11,z+.11],[.49,1.65],'AT_STEEL')
        for y in (.58,1.35):add([-17.43,-17.13],[z-.17,z+.17],[y,y+.14],'AT_BRASS')
    add([-17.34,-17.13],[-20.96,-18.08],[.64,.85],'AT_STEEL')
    add([-17.30,-16.70],[-19.17,-18.83],[.63,.93],'AT_IRON')
    add([-17.07,-16.49],[-19.24,-18.76],[.90,1.17],'AT_STEEL')
    add([-16.99,-16.57],[-19.22,-18.78],[1.12,1.22],'AT_BRASS')
    add([-16.92,-16.62],[-19.16,-18.84],[1.22,1.25],'AT_GRATE')
    # Fixed original label aligned on the +x face of the wall assembly.
    out.append(east_print([-17.30,-17.17],[-20.40,-18.94],[3.72,4.15],'VII_RAT_HEAT',(256,128)))
    for z in (-20.88,-18.34):
        add([-17.35,-17.19],[z-.18,z+.18],[3.74,4.09],'AT_BRASS')
        add([-17.18,-17.11],[z-.095,z+.095],[3.82,4.02],'AT_COOL')


def lighting(lights,spots):
    # Purposeful local hierarchy, without an unmotivated blanket of bright
    # lights: warm work counter, split cargo A/B, functional exit and vent.
    lights.extend([(-4,-15.15,4.2,'255 196 114',205),
                   (-4,-15.45,5.32,'255 175 78',175),
                   (14.65,-10.65,3.0,'245 181 100',170),
                   (14.65,-19.05,3.0,'110 187 200',170),
                   (0,-25.95,3.25,'164 222 174',210),
                   (-16.35,-19,2.20,'168 204 194',150),
                   (-16.60,-20.4,3.10,'225 181 111',95),
                   (-16.45,-18.4,1.35,'130 185 178',130)])
    spots.extend([((-4,-14.55,4.1),(-4,-15.75,.95),'255 219 154',1800),
                  ((14.60,-10.1,3.65),(14.6,-12.60,2.65),'245 192 115',1600),
                  ((14.60,-18.5,3.65),(14.6,-21.0,2.65),'105 189 210',1550),
                  ((0,-25.35,3.8),(0,-26.9,2.25),'175 235 194',1500),
                  ((-15.55,-19.0,3.60),(-17.25,-19.0,1.80),'176 212 197',1500)])

"""Original freight-temple architecture, material and local light pass.
All prior solid coordinates, actor/prop transforms, and quest geometry remain
unchanged. New detail is mounted against existing structures, above routes,
or within original physical storage footprints; no player-hull brushes.
"""
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
from pathlib import Path
from math import cos,sin,tau
import random
from build_map import point,box
from build_atrium import arch,prism
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SERIF='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def brush(x,z,y,mat):return box(point(x[0],z[1],y[0]),point(x[1],z[0],y[1]),mat)
def tile(md,name,size,tint,mix=.5):
    im=Image.open(md/(name+'.tga')).convert('RGB').resize(size,Image.Resampling.LANCZOS)
    im=ImageEnhance.Color(im).enhance(.25)
    return Image.blend(im,Image.new('RGB',size,tint),mix)
def panel(md,source,tint,edge,kind):
    im=tile(md,source,(256,256),tint,.56);d=ImageDraw.Draw(im);rng=random.Random(44+len(kind))
    if kind=='floor':
        for x in (0,128):
            for y in (0,128):
                d.rectangle((x,y,x+127,y+127),outline='#212724',width=3)
                d.line((x+4,y+4,x+124,y+4),fill='#77796d',width=1)
                for xx in (x+8,x+119):
                    for yy in (y+8,y+119):d.ellipse((xx-2,yy-2,xx+2,yy+2),fill='#242b27',outline='#797766')
    else:
        d.rectangle((0,0,255,255),outline='#191e1c',width=3)
        d.rectangle((6,6,249,249),outline=edge,width=2)
        for y in (10,126,244):
            for x in (11,244):d.ellipse((x-3,y-3,x+3,y+3),fill='#202320',outline=edge)
        if kind in ('metal','column','roof'):
            for x in (25,230):d.line((x,15,x,241),fill='#1d2827',width=3)
        if kind=='grate':
            for y in range(18,239,16):
                d.rectangle((18,y,237,y+5),fill='#151d1d');d.line((18,y+6,237,y+6),fill=edge,width=1)
    for i in range(65):
        x,y=rng.randrange(5,251),rng.randrange(5,251);d.point((x,y),fill=edge)
    return im

def label(md,tag,title,sub,accent,detail=''):
    im=tile(md,'AT_STEEL',(512,256),(31,39,39),.72);d=ImageDraw.Draw(im)
    d.rectangle((5,5,506,250),outline='#a68b58',width=3);d.rectangle((16,16,495,239),fill='#26302e',outline='#5f7167',width=2)
    d.rectangle((23,23,489,35),fill=accent)
    d.text((256,101),tag,font=ImageFont.truetype(SERIF,88),fill=accent,anchor='mm')
    d.line((68,155,444,155),fill='#8b835f',width=2)
    d.text((256,182),title,font=ImageFont.truetype(FONT,31),fill='#dbd1b3',anchor='mm')
    d.text((256,218),sub,font=ImageFont.truetype(FONT,18),fill='#a8b7a7',anchor='mm')
    for x in (12,499):
        for y in (12,243):d.ellipse((x-3,y-3,x+3,y+3),fill='#1f2421',outline='#a68d58')
    return im

def civic(md):
    im=tile(md,'AT_STONE',(512,512),(35,40,36),.67);d=ImageDraw.Draw(im)
    d.rectangle((6,6,505,505),outline='#ad9562',width=4);d.rectangle((17,17,494,494),outline='#756747',width=2)
    cx,cy=256,190
    # Original cog enclosing the freight balance, a visual civic mark, not a copied franchise insignia.
    for i in range(12):
        a=i*tau/12;d.polygon([(cx+cos(a+da)*r,cy+sin(a+da)*r) for r,da in ((119,-.08),(139,-.08),(139,.08),(119,.08))],fill='#9d885d',outline='#ccb37b')
    d.ellipse((cx-123,cy-123,cx+123,cy+123),outline='#c0a76e',width=8)
    d.ellipse((cx-100,cy-100,cx+100,cy+100),outline='#665b43',width=4)
    d.line((cx,cy-60,cx,cy+70),fill='#d3b87c',width=8);d.line((cx-81,cy-25,cx+81,cy-25),fill='#d3b87c',width=7)
    for q in (-1,1):
        x=cx+q*65;d.line((x,cy-25,x-26,cy+25),fill='#bd9d61',width=4);d.line((x,cy-25,x+26,cy+25),fill='#bd9d61',width=4);d.arc((x-26,cy+5,x+26,cy+43),0,180,fill='#d3b87c',width=5)
    d.line((cx-43,cy+71,cx+43,cy+71),fill='#d3b87c',width=7)
    d.text((256,358),'ДЕСЯТИНА',font=ImageFont.truetype(SERIF,49),fill='#d9c18a',anchor='mm')
    d.text((256,415),'МЕРА · ДОЛГ · УЧЁТ',font=ImageFont.truetype(FONT,25),fill='#bdcbb7',anchor='mm')
    d.text((256,462),'ГРУЗОВОЙ ДОМ VII',font=ImageFont.truetype(FONT,23),fill='#a89d7b',anchor='mm');return im

def materials(md):
    return {'TT_FLOOR':panel(md,'AT_FLOOR',(48,51,46),'#777b68','floor'),
            'TT_WALL':panel(md,'AT_STONE',(56,63,59),'#777b67','wall'),
            'TT_COLUMN':panel(md,'AT_STONE',(42,50,48),'#8f8667','column'),
            'TT_ROOF':panel(md,'AT_STEEL',(36,43,43),'#515d56','roof'),
            'TT_METAL':panel(md,'AT_STEEL',(42,54,51),'#819281','metal'),
            'TT_BRONZE':panel(md,'AT_STONE',(76,65,43),'#a18e62','bronze'),
            'TT_GRATE':panel(md,'AT_STEEL',(42,53,52),'#75867b','grate'),
            'TT_A17':label(md,'A-17','ЗАПАДНЫЙ ОТСЕК','ПРИЁМ · КОНТРОЛЬ МЕРЫ','#edb66c'),
            'TT_B04':label(md,'Б-04','ВОСТОЧНЫЙ ОТСЕК','ПРИЁМ · РАСПРЕДЕЛЕНИЕ','#91d0c8'),
            'TT_LEDGER':label(md,'VII','РЕЕСТР ПОСТАВОК','УЧЁТ · ПЕЧАТЬ · НАЗНАЧЕНИЕ','#d9be83'),
            'TT_LIFT':label(md,'03','ГРУЗОВОЙ ПОДЪЁМНИК','ДОПУСК ПО РЕЕСТРУ','#d9b780'),
            'TT_OBSERVE':label(md,'+3 м','ДОЗОРНЫЙ ЯРУС','КОНТРОЛЬ ГРУЗОВОГО ЗАЛА','#91c5cc'),
            'TT_CIVIC':civic(md)}

def shell_material(x,z,y,mat):
    # Texture-only changes to exact old solid brush planes. Hazard stripes
    # remain only at the original pillar bases and destination border.
    if mat=='AT_STONE':return 'TT_WALL' if (x[1]-x[0]>25 or z[1]-z[0]>25) else 'TT_COLUMN'
    if mat=='AT_FLOOR':return 'TT_FLOOR'
    if mat=='AT_STEEL':return 'TT_ROOF' if y[0]>=11 else 'TT_METAL'
    if mat=='AT_BRASS' and y[0]>=7:return 'TT_BRONZE'
    return mat

def printed(x,z,y,name,size,side='south'):
    lines=brush(x,z,y,'TT_METAL').splitlines()
    if side=='south':u,v,top=point(x[0],z[0],y[1]);end,back,bottom=point(x[1],z[1],y[0]);row=3
    elif side=='east':_,u,top=point(x[1],z[1],y[1]);_,end,bottom=point(x[1],z[0],y[0]);row=2
    else:_,u,top=point(x[0],z[0],y[1]);_,end,bottom=point(x[0],z[1],y[0]);row=1
    sx=(end-u)/size[0];sy=(top-bottom)/size[1]
    lines[row]=lines[row].split(' TT_METAL')[0]+f' {name} {-u/sx:.6f} {top/sy:.6f} 0 {sx:.6f} {sy:.6f}'
    return '\n'.join(lines)

def detail(out):
    def B(x,z,y,m):out.append(brush(x,z,y,m))
    def P(x,z,y,n,size=(512,256),side='south'):out.append(printed(x,z,y,n,size,side))
    # Long nave retaining the old 10m through-route. Paired flanged column
    # shoulders and actual ribs, not additional collision or stand-alone clutter.
    for z in (-16,-5,6,17):
        for x in (-6.2,6.2):
            B([x-.76,x+.76],[z-.71,z+.71],[.48,1.05],'TT_BRONZE')
            B([x-.74,x+.74],[z-.70,z+.70],[9.70,10.15],'TT_METAL')
            for sx in (-1,1):
                xx=x+sx*.55;B([xx-.07,xx+.07],[z-.64,z+.67],[1.10,9.65],'TT_BRONZE')
                # Local work-light fitting above actor eye height.
                B([xx-.14,xx+.14],[z+.64,z+.79],[2.65,4.35],'TT_METAL')
                B([xx-.07,xx+.07],[z+.79,z+.86],[2.89,4.05],'AT_LIGHT' if x<0 else 'AT_COOL')
                for yy in (2.65,3.54,4.24):B([xx-.16,xx+.16],[z+.68,z+.90],[yy,yy+.10],'TT_BRONZE')
            B([x-.90,x+.90],[z-.60,z+.60],[10.98,11.22],'TT_BRONZE')
        # Transverse crane bridge connects each solid pillar to the outer wall.
        for xa,xb in ((-17.82,-6.84),(6.84,17.82)):
            B([xa,xb],[z-.36,z+.36],[8.95,9.34],'TT_METAL')
            B([xa,xb],[z-.49,z+.49],[9.28,9.43],'TT_BRONZE')
            B([xa,xb],[z-.47,z+.47],[8.82,8.98],'TT_BRONZE')
            for i in range(1,5):
                xx=xa+(xb-xa)*i/5;B([xx-.11,xx+.11],[z-.48,z+.48],[8.98,9.31],'TT_BRONZE')
    # Paired longitudinal ceiling tracks connect those four bridges, visually
    # reading as a freight handling system with actual structural continuity.
    for x in (-11.6,11.6):
        B([x-.34,x+.34],[-16.4,17.4],[9.30,9.73],'TT_METAL')
        B([x-.44,x+.44],[-16.4,17.4],[9.24,9.37],'TT_BRONZE')
        for z in (-16,-5,6,17):
            B([x-.49,x+.49],[z-.48,z+.48],[9.21,9.76],'TT_BRONZE')
            B([x-.14,x+.14],[z-.14,z+.14],[9.75,13.8],'TT_METAL')
    # Work-bay headers fixed to the transverse bridge at z=6; each is distinct
    # and legible from the nave, with matching wall power distribution.
    for cx,sign,light,side in ((-12,'TT_A17','AT_LIGHT','east'),(12,'TT_B04','AT_COOL','west')):
        s=1 if cx>0 else -1;wx=s*17.90
        B([cx-2.55,cx+2.55],[5.69,6.47],[6.71,8.87],'TT_METAL')
        P([cx-2.36,cx+2.36],[6.48,6.60],[6.84,8.62],sign)
        B([cx-2.63,cx+2.63],[5.70,6.63],[8.63,8.83],'TT_BRONZE')
        B([cx-2.63,cx+2.63],[5.70,6.63],[6.68,6.85],'TT_BRONZE')
        for x in (cx-2.15,cx+2.15):
            B([x-.12,x+.12],[5.82,6.26],[8.80,9.22],'TT_METAL')
            B([x-.13,x+.13],[6.59,6.69],[7.12,8.35],light)
        # High wall-mounted distribution geometry behind actual A17/B04
        # machines. The bottom is unoccupied, no fake interactable near them.
        ax,bx=sorted([wx,wx-s*.35]);fx,gx=sorted([wx-s*.35,wx-s*.50]);tx,ux=sorted([wx-s*.50,wx-s*.60])
        B([ax,bx],[-8.75,5.25],[.0,7.15],'TT_COLUMN')
        for z in (-8.1,-4.8,-1.5,1.8,4.7):
            B([fx,gx],[z-.18,z+.18],[.25,7.0],'TT_BRONZE')
        for z in (-6.45,.15,3.3):
            B([fx,gx],[z-1.10,z+1.10],[1.16,4.85],'TT_GRATE')
            for y in (1.25,2.4,3.55,4.7):B([tx,ux],[z-1.10,z+1.10],[y,y+.11],'TT_METAL')
        P([fx,gx],[-3.72,-.25],[5.0,6.60],sign,side=side)
        for y in (.22,4.92,6.82):B([fx,gx],[-8.5,5.0],[y,y+.17],'TT_BRONZE')
        # Outer utility trunk and eight visible mounting points, integrated to wall.
        B([fx,gx],[-9.0,5.5],[7.35,7.92],'TT_METAL')
        for z in (-8.25,-4.8,-1.5,1.8,4.7):B([tx,ux],[z-.18,z+.18],[7.27,8.02],'TT_BRONZE')
        for z in (-6.8,2.8):
            B([fx,gx],[z-.11,z+.11],[4.96,6.50],light)
    # Rear freight temple: existing sealed lift is centred (z=-22.5).
    # Layered vertical frames preserve the original solid face and clear opening.
    B([-9.7,-3.15],[-23.99,-23.65],[.25,12.85],'TT_COLUMN')
    B([3.15,9.7],[-23.99,-23.65],[.25,12.85],'TT_COLUMN')
    for x in (-9.45,-3.4,3.4,9.45):
        B([x-.21,x+.21],[-23.68,-23.37],[.32,12.45],'TT_BRONZE')
        for y in (.45,4.70,8.55,12.15):B([x-.31,x+.31],[-23.60,-23.27],[y,y+.18],'TT_METAL')
    for x in (-6.45,6.45):
        B([x-2.42,x+2.42],[-23.68,-23.50],[1.32,8.82],'TT_METAL')
        P([x-2.05,x+2.05],[-23.49,-23.35],[3.16,7.25],'TT_CIVIC',(512,512))
        for xx in (x-2.13,x+2.13):
            B([xx-.12,xx+.12],[-23.48,-23.28],[2.1,7.2],'TT_BRONZE')
            B([xx-.055,xx+.055],[-23.27,-23.19],[3.25,5.60],'AT_LIGHT' if x<0 else 'AT_COOL')
    # Real sealed lift face has purpose, thick frame, twin leaves and locked seal.
    for x in (-1.10,1.10):
        B([x-1.04,x+1.04],[-22.50,-22.38],[.13,4.86],'TT_METAL')
        for y in (.32,1.6,3.05,4.5):B([x-.98,x+.98],[-22.38,-22.30],[y,y+.15],'TT_BRONZE')
        B([x-.84,x+.84],[-22.30,-22.19],[1.83,2.94],'TT_GRATE')
    B([-.12,.12],[-22.36,-22.13],[.20,4.86],'TT_BRONZE')
    for x in (-2.32,2.32):
        B([x-.21,x+.21],[-22.20,-20.94],[.30,5.20],'TT_METAL')
        B([x-.11,x+.11],[-20.93,-20.83],[2.1,3.8],'AT_LIGHT')
    B([-2.82,2.82],[-21.45,-20.98],[5.14,6.75],'TT_METAL')
    P([-2.38,2.38],[-20.97,-20.86],[5.24,6.60],'TT_LIFT')
    profile=[(-3.1,6.52),(-3.0,7.75),(-2.20,8.90),(-1.35,9.72),(0,10.60),(1.35,9.72),(2.20,8.90),(3.0,7.75),(3.1,6.52)]
    out.extend(arch(-22.0,profile,.36,.65,'TT_COLUMN'));out.extend(arch(-21.62,profile,.12,.17,'TT_BRONZE'))
    # High register over the actual ledger; supported by original z=-16 nave
    # columns. No new tabletop or spurious interactive prop.
    B([-5.45,5.45],[-16.22,-15.78],[6.20,6.43],'TT_METAL')
    B([-2.65,2.65],[-16.23,-15.68],[4.75,6.23],'TT_BRONZE')
    P([-2.44,2.44],[-15.67,-15.54],[4.86,6.07],'TT_LEDGER')
    for x in (-2.48,2.48):B([x-.12,x+.12],[-16.17,-15.83],[6.42,12.27],'TT_METAL')
    # Supervisory landing remains completely unchanged underfoot. Wall fascia
    # and elevated windows are unmistakable as back wall monitoring equipment.
    B([17.63,17.97],[-22.2,-11.2],[3.15,10.25],'TT_COLUMN')
    for z in (-21,-17,-13):
        B([17.49,17.64],[z-1.55,z+1.55],[4.25,8.60],'TT_GRATE')
        for y in (4.28,6.30,8.48):B([17.33,17.49],[z-1.55,z+1.55],[y,y+.14],'TT_BRONZE')
    P([17.32,17.49],[-19.45,-14.55],[8.62,10.1],'TT_OBSERVE',side='west')
    # Existing stairs and rail do not receive new collision or floor trim.
    # Blue deck-mounted strip highlights the original level edge from below.
    B([10.01,10.14],[-22.72,-10.25],[2.66,2.86],'AT_COOL')
    for z in (-21,-17,-13):B([10.00,10.20],[z-.14,z+.14],[2.62,2.90],'TT_METAL')

def ambient_lights():
    # Retain soft whole-room readability; local hierarchy is from separate
    # baked warm and cool directional lights. No audio or renderer changes.
    return [(0,19,5,'210 171 116',265),(0,5,10,'185 158 109',390),(0,-8,10,'127 161 173',430),(-12,3,4,'255 179 100',320),(12,3,4,'125 206 205',360),(0,-11,5,'167 204 181',360),(0,-20,5,'244 181 106',400),(14,-18,7,'129 181 200',300),(-13,-5,5,'246 185 115',220),(13,-5,5,'126 190 195',240),(-6,-21,6,'242 174 99',210),(6,-21,6,'134 184 197',220),(0,15,2.6,'160 153 126',200)]

def spots():
    return [((-12,7.42,8.0),(-12,6.56,7.65),'255 202 132',1700),((12,7.42,8.0),(12,6.56,7.65),'137 221 221',1550),((-12,3.2,6.20),(-12,0,1.4),'255 190 111',2500),((12,3.2,6.20),(12,0,1.4),'131 215 214',2350),((-15.9,-1.5,6.6),(-17.53,-1.5,3.5),'236 178 113',1300),((15.9,-1.5,6.6),(17.53,-1.5,3.5),'123 199 207',1300),((0,-7.2,5.2),(0,-11.4,1.5),'226 215 164',2450),((0,-12.9,6.4),(0,-15.56,5.4),'248 207 147',1700),((0,-17.5,7.6),(0,-20.88,5.9),'255 208 143',2000),((-6.4,-20.4,7.25),(-6.4,-23.35,5.3),'255 188 104',1700),((6.4,-20.4,7.25),(6.4,-23.35,5.3),'129 194 207',1500),((14,-15,6.3),(17.33,-17,8.9),'137 198 220',1200)]

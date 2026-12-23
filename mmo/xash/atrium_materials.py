"""Art authoring for the P2 map. Source color swatches and hand-authored
height masks are intentionally separate. No third-party textures."""
import math
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops,ImageOps,ImageFilter,ImageEnhance
from build_material_lab import material

ROOT=Path(__file__).resolve().parent/'art-source'
def periodic(image,edge=32):
    """Blend opposite edges to identical texels, then repeat on the Y axis."""
    s=image.width
    for rotate in (False,True):
        if rotate:image=image.transpose(Image.Transpose.ROTATE_90)
        left=image.crop((0,0,edge,s));right=ImageOps.mirror(image.crop((s-edge,0,s,s)))
        avg=Image.blend(left,right,.5);mask=Image.new('L',(edge,s))
        mask.putdata([round(255*.5*(1+math.cos(math.pi*x/(edge-1)))) for _ in range(s) for x in range(edge)])
        image.paste(Image.composite(avg,left,mask),(0,0))
        image.paste(ImageOps.mirror(Image.composite(avg,right,mask)),(s-edge,0))
        if rotate:image=image.transpose(Image.Transpose.ROTATE_270)
    return image
def load(kind,size):
    return periodic(Image.open(ROOT/('hive-weathered-'+kind+'.jpg')).convert('RGB').resize((size,size),Image.Resampling.LANCZOS),max(12,size//32))
def normal_from_height(height):
    s=height.width;src=height.filter(ImageFilter.GaussianBlur(max(.8,s/480))).load();normal=Image.new('RGB',(s,s));np=normal.load()
    for y in range(s):
        for x in range(s):
            dx=(src[(x+1)%s,y]-src[(x-1)%s,y])/23;dy=(src[x,(y+1)%s]-src[x,(y-1)%s])/23
            ln=math.sqrt(dx*dx+dy*dy+1);np[x,y]=(round(127.5*(1-dx/ln)),round(127.5*(1+dy/ln)),round(127.5*(1+1/ln)))
    return normal
def authored(name,source):
    if name not in ('AT_STONE','AT_FLOOR','AT_STEEL','AT_RAIL','AT_PAINT','AT_BRASS'):
        return material(source,512)
    s=1024 if name in ('AT_STONE','AT_STEEL') else 512
    stone=name in ('AT_STONE','AT_FLOOR');base=load('stone' if stone else 'steel',s)
    # Tactile roughness estimated from non-directional substrate detail only;
    # structural relief and seam geometry are explicit, independent masks.
    gray=base.convert('L');high=ImageChops.subtract(gray,gray.filter(ImageFilter.GaussianBlur(s/150)),scale=1,offset=128)
    height=Image.blend(Image.new('L',(s,s),128),high,.18)
    grout=Image.new('L',(s,s),255);h=ImageDraw.Draw(height);g=ImageDraw.Draw(grout)
    w=max(2,s//130)
    def seam(x0,y0,x1,y1,width=w):
        h.line((x0,y0,x1,y1),fill=71,width=width);g.line((x0,y0,x1,y1),fill=126,width=max(1,width//2))
    if name=='AT_STONE':
        for y in (0,s//2,s-1):seam(0,y,s-1,y)
        for y,x in ((0,s//2),(s//2,s//4),(s//2,3*s//4)):seam(x,y,x,min(s-1,y+s//2))
    elif name=='AT_FLOOR':
        for v in (0,s//4,s//2,3*s//4,s-1):seam(v,0,v,s-1);seam(0,v,s-1,v)
        base=ImageEnhance.Brightness(base).enhance(.82)
    elif name in ('AT_STEEL','AT_PAINT','AT_BRASS'):
        for y in (0,s//2,s-1):seam(0,y,s-1,y,w*2)
        for y in (s//9,s//2+s//9):
            for x in (s//17,16*s//17):
                r=max(4,s//96);h.ellipse((x-r,y-r,x+r,y+r),fill=185);g.ellipse((x-r,y-r,x+r,y+r),fill=202)
        if name=='AT_PAINT':
            tint=ImageOps.colorize(gray,(15,35,33),(93,122,103));base=Image.blend(base,tint,.55)
        if name=='AT_BRASS':
            tint=ImageOps.colorize(gray,(35,22,12),(155,110,50));base=Image.blend(base,tint,.65)
            # Narrow mechanical hazard strip, not a flashing UI cue.
            gd=ImageDraw.Draw(base)
            for x in range(-s,s*2,s//5):
                gd.polygon([(x,s*3//4),(x+s//10,s*3//4),(x+s//4,s-1),(x+s*3//20,s-1)],fill=(133,100,42))
    base=ImageChops.multiply(base,grout.convert('RGB'))
    # Exact lower/upper edge match after structural authoring.
    base=periodic(base,max(4,s//64));height=periodic(height.convert('RGB'),max(4,s//64)).convert('L')
    return base,normal_from_height(height),height

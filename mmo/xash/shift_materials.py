"""Original Shift VII art-pass materials. Diffuse substrates are generated;
structural relief is hand-authored and normals are tangent-space proxies,
not a claim of measured or full PBR material scans."""
import argparse,hashlib,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops,ImageOps,ImageFilter
from atrium_materials import periodic,normal_from_height

ROOT=Path(__file__).resolve().parent/'art-source'
MATS={
 'AT_STONE':('stone',1024,(34,39,36),(107,111,96),'masonry'),
 'AT_STEEL':('steel',1024,(26,33,36),(105,121,119),'steel'),
 'AT_FLOOR':('stone',512,(27,31,29),(88,95,88),'floor'),
 'AT_PAINT':('steel',512,(26,44,45),(83,124,113),'paint'),
 'AT_BRASS':('steel',512,(26,22,16),(109,84,48),'brass'),
 'AT_RAIL':('steel',256,(20,28,31),(93,107,111),'rail'),
 'AT_GLASS':('steel',256,(12,29,32),(71,113,112),'glass'),
 'AT_FABRIC':('stone',256,(37,23,22),(106,61,56),'fabric'),
 'AT_LIGHT':('steel',256,(24,29,28),(145,117,69),'lamp'),
 'AT_COOL':('steel',256,(17,32,34),(93,130,128),'lamp-cool'),
 'AT_RIB':('stone',512,(32,36,34),(112,116,99),'rib'),
 'AT_ARCHIVE':('stone',512,(28,38,39),(96,116,113),'archive'),
 'AT_SERVICE':('steel',512,(20,37,38),(75,117,108),'service'),
 'AT_MARK':('steel',256,(24,25,24),(125,106,57),'mark'),
 'AT_GRATE':('steel',512,(22,29,30),(79,98,100),'grate'),
 'AT_IRON':('steel',256,(11,17,19),(55,66,64),'iron')
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def make(name):
    source,size,low,high,style=MATS[name];f=ROOT/('shift-basalt-v2.jpg' if source=='stone' else 'shift-steel-v2.jpg')
    raw=periodic(Image.open(f).convert('RGB').resize((size,size),Image.Resampling.LANCZOS),size//32)
    gray=ImageOps.autocontrast(raw.convert('L'),cutoff=1)
    # Keep albedo contrast controlled, let actual BSP lights make the scene.
    base=ImageOps.colorize(gray,low,high)
    hi=ImageChops.subtract(gray,gray.filter(ImageFilter.GaussianBlur(size/95)),scale=1,offset=128)
    height=Image.blend(Image.new('L',(size,size),128),hi,.23)
    mask=Image.new('L',(size,size),255); h=ImageDraw.Draw(height); m=ImageDraw.Draw(mask);d=ImageDraw.Draw(base)
    w=max(3,size//100)
    def groove(x0,y0,x1,y1,width=w,deep=64):
        h.line((x0,y0,x1,y1),fill=deep,width=width)
        m.line((x0,y0,x1,y1),fill=145,width=max(1,width//2))
    def bolt(x,y,r):
        h.ellipse((x-r,y-r,x+r,y+r),fill=179)
        h.line((x-r//2,y,x+r//2,y),fill=111,width=max(1,r//3))
        m.ellipse((x-r,y-r,x+r,y+r),fill=215)
    if style in ('masonry','archive'):
        rows=2 if style=='masonry' else 4
        for row in range(rows+1):
            y=min(size-1,row*size//rows);groove(0,y,size-1,y,w)
        for row in range(rows):
            for col in range(2):
                x=(col*size//2+(size//4 if row%2 else 0))%size;groove(x,row*size//rows,x,min(size-1,(row+1)*size//rows),w)
    elif style=='floor':
        for v in (0,size//2,size-1):groove(0,v,size-1,v,w);groove(v,0,v,size-1,w)
        for x in (size//16,15*size//16):
            for y in (size//16,15*size//16):bolt(x,y,size//100)
    elif style in ('steel','paint','brass','rail'):
        for y in (0,size//2,size-1):groove(0,y,size-1,y,w*2)
        for x in (size//12,11*size//12):
            for y in (size//10,4*size//10,6*size//10,9*size//10):bolt(x,y,size//80)
        if style=='rail':
            for v in (size//5,size*4//5):groove(v,0,v,size-1,w*2,78)
    elif style=='rib':
        for x in (size//12,size//5,size*4//5,size*11//12):
            h.line((x,0,x,size-1),fill=175,width=w*2);m.line((x-w,0,x-w,size-1),fill=175,width=w)
        for y in (0,size//2,size-1):groove(0,y,size-1,y,w*2)
    elif style=='service':
        for y in range(size//8,size,size//8):groove(size//12,y,size*11//12,y,w*2,57)
        for x in (size//16,size*15//16):h.line((x,0,x,size-1),fill=168,width=w*2)
    elif style=='mark':
        for x in range(-size,size*2,size//4):d.polygon([(x,0),(x+size//9,0),(x+size//3,size-1),(x+size//3-size//9,size-1)],fill=(116,89,48))
        groove(0,size//16,size-1,size//16,w);groove(0,size*15//16,size-1,size*15//16,w)
    elif style=='grate':
        # Original industrial deck plates: inset vents, bolt heads and
        # anti-slip bars on the steel substrate, no baked directional light.
        for v in (0,size//2,size-1):
            groove(0,v,size-1,v,w*2,45);groove(v,0,v,size-1,w*2,45)
        for ox in (0,size//2):
            for oy in (0,size//2):
                left,right=ox+size//12,ox+size//2-size//12
                top,bottom=oy+size//10,oy+size//2-size//10
                for y in range(top,bottom,size//30):
                    h.rectangle((left,y,right,y+size//72),fill=43);d.rectangle((left,y,right,y+size//72),fill=(16,23,24))
                for x in (ox+size//28,ox+size//2-size//28):
                    for y in (oy+size//28,oy+size//2-size//28):bolt(x,y,size//95)
    elif style=='iron':
        for v in (0,size//2,size-1):groove(0,v,size-1,v,w*2)
        for y in (size//10,size//2,9*size//10):bolt(size//10,y,size//25);bolt(9*size//10,y,size//25)
    elif style=='fabric':
        for v in range(0,size,8):groove(v,0,v,size-1,1,116);groove(0,v,size-1,v,1,140)
    elif style=='glass':
        for x in (0,size//2,size-1):groove(x,0,x,size-1,w*3)
    luma=None
    if style.startswith('lamp'):
        x0,x1=size//10,size*9//10;y0,y1=size//3,size*2//3
        colour=(219,172,91) if style=='lamp' else (103,202,187)
        d.rectangle((x0,y0,x1,y1),fill=colour);h.rectangle((x0,y0,x1,y1),fill=184)
        luma=Image.new('RGB',(size,size));ImageDraw.Draw(luma).rectangle((x0+3,y0+3,x1-3,y1-3),fill=colour)
    base=ImageChops.multiply(base,mask.convert('RGB'))
    edge=max(4,size//64);base=periodic(base,edge);height=periodic(height.convert('RGB'),edge).convert('L')
    return base,normal_from_height(height),height,luma,sha(f)
def generate(out):
    out.mkdir(parents=True,exist_ok=True);records=[]
    for name in MATS:
        diffuse,normal,height,luma,source=make(name)
        files=[]
        for suffix,img in [('',diffuse),('_normal',normal),('_height',height),('_luma',luma)]:
            if img is None:continue
            ext='.png' if suffix=='_height' else '.tga';p=out/(name+suffix+ext);img.save(p);files.append({'name':p.name,'sha256':sha(p),'bytes':p.stat().st_size})
        records.append({'material':name,'sourceSha256':source,'size':diffuse.width,'files':files,'normalMethod':'authored periodic grayscale relief + subtle substrate highpass'})
    (out/'manifest.json').write_text(json.dumps(records,indent=2)+'\n')
    return records
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print('Materials generated:',len(generate(a.output)))

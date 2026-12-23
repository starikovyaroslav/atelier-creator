"""Original, deterministic GoldSrc index-alpha sprite for native steam.
No source graphics, game files, or third-party assets are required."""
from pathlib import Path
from struct import pack
import hashlib,json,math,random
from PIL import Image,ImageFilter
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'.build/atrium-fx'
SIZE=64

def steam_pixels():
    # Layered low-frequency turbulence with a soft radial envelope. Alpha is
    # stored as the pixel index; palette entry 255 supplies the base colour.
    rng=random.Random(74117)
    layers=[]
    for size,weight in [(5,.55),(9,.28),(17,.12),(33,.05)]:
        tile=Image.new('L',(size,size));tile.putdata([rng.randrange(256) for _ in range(size*size)])
        layers.append((list(tile.resize((SIZE,SIZE),Image.Resampling.BICUBIC).getdata()),weight))
    alpha=[]
    for y in range(SIZE):
        for x in range(SIZE):
            i=y*SIZE+x;u=(x-31.5)/31.5;v=(y-31.5)/31.5;r=math.hypot(u,v)
            envelope=max(0,1-r*r)**2.1
            turbulence=sum(a[i]*w/255. for a,w in layers)
            alpha.append(min(255,round(250*envelope*(.35+.65*turbulence))))
    image=Image.new('L',(SIZE,SIZE));image.putdata(alpha)
    return image.filter(ImageFilter.GaussianBlur(.8)).tobytes()

def build(out=OUT):
    out.mkdir(parents=True,exist_ok=True)
    pixels=steam_pixels()
    # IDSP v2, view-parallel, SPR_INDEXALPHA, one 64x64 frame.
    header=pack('<4siiifiiifi',b'IDSP',2,2,2,math.hypot(SIZE,SIZE)/2,SIZE,SIZE,1,0.,0)
    palette=bytes([185,194,191])*256
    frame=pack('<iiiii',0,-SIZE//2,SIZE//2,SIZE,SIZE)
    sprite=header+pack('<H',256)+palette+frame+pixels
    file=out/'atrium_steam.spr';file.write_bytes(sprite)
    manifest={'version':1,'file':file.name,'bytes':len(sprite),'sha256':hashlib.sha256(sprite).hexdigest(),'size':SIZE,'source':'original seeded procedural index-alpha sprite'}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest

if __name__=='__main__':print(build())

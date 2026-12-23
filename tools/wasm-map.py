"""Generate original GoldSrc map geometry and WAD3 textures. No Valve art."""
from pathlib import Path
from struct import pack
import argparse, subprocess, shutil
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'wasm-lab/source'
DEST=ROOT/'wasm-lab/game/maps'
SRC.mkdir(parents=True,exist_ok=True); DEST.mkdir(parents=True,exist_ok=True)
def texture(name, colors, style):
    im=Image.new('RGB',(64,64),colors[0]); d=ImageDraw.Draw(im)
    if style=='floor':
        for y in range(0,64,16):
            for x in range(0,64,16):
                d.rectangle((x,y,x+15,y+15),fill=colors[(x//16+y//16)%2]);d.line((x,y,x+15,y),fill=colors[2]);d.line((x,y,x,y+15),fill=colors[2])
    elif style=='wall':
        d.rectangle((1,1,62,62),outline=colors[1],width=2);d.line((0,48,63,48),fill=colors[2],width=3);d.line((0,52,63,52),fill=colors[1])
    else:
        d.rectangle((2,2,61,61),fill=colors[1]);d.rectangle((7,7,56,56),outline=colors[2],width=2)
    pal=im.quantize(colors=256); palette=bytes(pal.getpalette()[:768]).ljust(768,b"\0"); levels=[pal.resize((64>>i,64>>i),Image.Resampling.NEAREST).tobytes() for i in range(4)]
    offset=40; offsets=[]
    for level in levels: offsets.append(offset); offset+=len(level)
    return pack('<16s6I',name.encode(),64,64,*offsets)+b''.join(levels)+pack('<H',256)+palette+b'\0\0'
def wad():
    textures=[('AT_FLOOR',((56,64,68),(65,72,74),(39,45,51)),'floor'),('AT_WALL',((102,108,105),(50,69,65),(184,128,57)),'wall'),('AT_METAL',((30,35,44),(46,79,85),(149,166,153)),'panel'),('AT_LAMP',((198,170,100),(223,198,139),(255,239,186)),'panel'),('AT_RED',((77,37,31),(135,62,42),(208,130,68)),'panel')]
    chunks=[];directory=[];pos=12
    for name,colors,style in textures:
        data=texture(name,colors,style);chunks.append(data);directory.append(pack('<iiiBBH16s',pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    (SRC/'atelier.wad').write_bytes(pack('<4sii',b'WAD3',len(textures),pos)+b''.join(chunks)+b''.join(directory))
def box(lo,hi,tex):
    x,y,z=lo;X,Y,Z=hi
    # GoldSrc plane order: outward via cross(p0-p1,p2-p1).
    pts=[((x,y,z),(x,Y,z),(x,Y,Z)),((X,y,z),(X,y,Z),(X,Y,Z)),((x,y,z),(x,y,Z),(X,y,Z)),((x,Y,z),(X,Y,z),(X,Y,Z)),((x,y,z),(X,y,z),(X,Y,z)),((x,y,Z),(x,Y,Z),(X,Y,Z))]
    return '{\n'+'\n'.join(' '.join('( %d %d %d )'%p for p in pp)+' '+tex+' 0 0 0 1 1' for pp in pts)+'\n}'
def entity(**props):
    return '{\n'+'\n'.join(f'"{k}" "{v}"' for k,v in props.items())+'\n}'
def generate():
    wad()
    world=['{','"classname" "worldspawn"','"mapversion" "220"','"message" "ATELIER / WASM LAB"','"wad" "atelier.wad"']
    # Use classic map syntax (not Valve 220 axis syntax), and embedded textures.
    world[2]='"mapversion" "100"'
    for lo,hi,tex in [
      ((-320,-320,-32),(320,320,0),'AT_FLOOR'),((-320,-320,160),(320,320,192),'AT_METAL'),
      ((-320,-320,0),(-288,320,160),'AT_WALL'),((288,-320,0),(320,320,160),'AT_WALL'),
      ((-288,-320,0),(288,-288,160),'AT_WALL'),((-288,288,0),(288,320,160),'AT_WALL'),
      ((-52,76,0),(52,180,16),'AT_METAL'),
      ((-240,170,0),(-192,224,96),'AT_RED'),((192,170,0),(240,224,96),'AT_RED'),
      ((-200,-288,112),(200,-280,130),'AT_LAMP'),((-200,280,112),(200,288,130),'AT_LAMP')]:
        world.append(box(lo,hi,tex))
    world.append('}')
    world.extend([entity(classname='info_player_start',origin='0 -105 40',angle='90'),entity(classname='light',origin='0 0 140',_light='255 232 202 450'),entity(classname='light',origin='0 180 132',_light='190 228 255 350'),
        entity(classname='light',origin='0 -180 132',_light='255 232 220 350'),
        entity(classname='cycler',origin='0 128 16',angle='180',model='models/atelier_statue.mdl',sequence='0')])
    (SRC/'atelier_lab.map').write_text('\n'.join(world)+'\n')
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--tools',type=Path,required=True);args=parser.parse_args()
    generate()
    for tool,options in [('hlcsg',['-nowadtextures']),('hlbsp',[]),('hlvis',[]),('hlrad',['-extra'])]:
        subprocess.run([str((args.tools/tool).resolve()),*options,'atelier_lab.map'],cwd=SRC,check=True)
    shutil.copy2(SRC/'atelier_lab.bsp',DEST/'atelier_lab.bsp')
if __name__=='__main__': main()

"""Compile Hive's canonical server collision layout to a GoldSrc BSP.

The browser game's world.json and server coordinates remain authoritative.
No Valve assets are needed to generate the map. Initial brush geometry is a
collision/layout milestone, not the finished gothic art pass.
"""
from pathlib import Path
from struct import pack
import argparse
import json
import subprocess
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
WORLD = json.loads((ROOT / "client/world.json").read_text())
UNITS_PER_METER = 36
# Original (x, y-up, z) -> GoldSrc (x, -z, y-up).
def point(x, z, y=0):
    return tuple(round(v * UNITS_PER_METER) for v in (x, -z, y))

def bounds(x, z, width, depth, height):
    return point(x-width/2, z+depth/2, 0), point(x+width/2, z-depth/2, height)

def box(lo, hi, texture):
    x,y,z=lo; X,Y,Z=hi
    assert x<X and y<Y and z<Z, (lo, hi)
    faces=[((x,y,z),(x,Y,z),(x,Y,Z)),((X,y,z),(X,y,Z),(X,Y,Z)),
           ((x,y,z),(x,y,Z),(X,y,Z)),((x,Y,z),(X,Y,z),(X,Y,Z)),
           ((x,y,z),(X,y,z),(X,Y,z)),((x,y,Z),(x,Y,Z),(X,Y,Z))]
    return "{\n"+"\n".join(" ".join("( %d %d %d )"%p for p in f)+f" {texture} 0 0 0 1 1" for f in faces)+"\n}"

def entity(classname, **props):
    return "{\n"+f'"classname" "{classname}"\n'+"\n".join(f'"{k}" "{v}"' for k,v in props.items())+"\n}"

def texture(name, colors, style):
    im=Image.new("RGB",(64,64),colors[0]); d=ImageDraw.Draw(im)
    if style=="floor":
        for i in range(0,64,16):
            d.line((i,0,i,63),fill=colors[1],width=1)
            d.line((0,i,63,i),fill=colors[1],width=1)
        d.line((0,30,63,30),fill=colors[2],width=3)
    elif style=="wall":
        d.rectangle((1,1,62,62),outline=colors[1],width=2)
        for j in (3,58):
            for i in (3,58): d.rectangle((i,j,i+2,j+2),fill=colors[2])
        d.line((0,44,63,44),fill=colors[2],width=3)
    elif style=="mark":
        d.rectangle((3,3,60,60),outline=colors[1],width=3)
        d.line((20,30,44,30),fill=colors[2],width=5)
        d.line((32,18,32,42),fill=colors[2],width=5)
    pal=im.quantize(colors=256); palette=bytes(pal.getpalette()[:768]).ljust(768,b"\0")
    levels=[pal.resize((64>>i,64>>i),Image.Resampling.NEAREST).tobytes() for i in range(4)]
    offsets=[]; offset=40
    for level in levels: offsets.append(offset); offset+=len(level)
    return pack("<16s6I",name.encode(),64,64,*offsets)+b"".join(levels)+pack("<H",256)+palette+b"\0\0"

def write_wad(path):
    textures=[
      ("HIVE_RT",((57,57,54),(33,34,34),(99,82,53)),"floor"),
      ("HIVE_MKT",((69,52,40),(38,33,30),(139,99,51)),"floor"),
      ("HIVE_MFR",((43,52,56),(28,35,41),(90,115,115)),"floor"),
      ("HIVE_BLD",((54,55,58),(31,35,39),(116,97,74)),"wall"),
      ("HIVE_GATE",((71,59,48),(38,40,40),(166,125,66)),"wall"),
      ("HIVE_PROP",((75,52,40),(38,37,37),(126,113,73)),"wall"),
      ("HIVE_TERM",((32,77,73),(109,156,135),(179,218,192)),"mark"),
      ("HIVE_CEIL",((25,26,28),(28,29,31),(30,31,32)),"plain")]
    pos=12; chunks=[]; directory=[]
    for name,colors,style in textures:
        data=texture(name,colors,style); chunks.append(data)
        directory.append(pack("<iiiBBH16s",pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    path.write_bytes(pack("<4sii",b"WAD3",len(textures),pos)+b"".join(chunks)+b"".join(directory))

def generate(directory):
    directory.mkdir(parents=True,exist_ok=True)
    write_wad(directory/"hive.wad")
    half=round(WORLD["size"]/2*UNITS_PER_METER)
    height=round((max(b[-1] for b in WORLD["buildings"])+6)*UNITS_PER_METER)
    thickness=32
    # Each district is a separate floor material, with contiguous boundaries.
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"message" "HIVE / SECTOR VII"','"wad" "hive.wad"']
    for z0,z1,mat in [(-43,-21,"HIVE_MFR"),(-21,18,"HIVE_MKT"),(18,43,"HIVE_RT")]:
        y0=point(0,z1)[1]-(thickness if z1==43 else 0); y1=point(0,z0)[1]+(thickness if z0==-43 else 0)
        world.append(box((-half-thickness,y0,-thickness),(half+thickness,y1,0),mat))
    for lo,hi in [((-half,-half,0),(-half+thickness,half,height)),
                  ((half-thickness,-half,0),(half,half,height)),
                  ((-half+thickness,-half,0),(half-thickness,-half+thickness,height)),
                  ((-half+thickness,half-thickness,0),(half-thickness,half,height)),
                  ((-half,-half,height),(half,half,height+thickness))]:
        # Place the four walls outside, rather than inside, the server boundary.
        if lo[0]==-half and hi[0]==-half+thickness: lo=(-half-thickness,lo[1],lo[2]); hi=(-half,hi[1],hi[2])
        elif lo[0]==half-thickness: lo=(half,lo[1],lo[2]); hi=(half+thickness,hi[1],hi[2])
        elif lo[1]==-half and hi[1]==-half+thickness: lo=(-half-thickness,-half-thickness,0); hi=(half+thickness,-half,height)
        elif lo[1]==half-thickness: lo=(-half-thickness,half,0); hi=(half+thickness,half+thickness,height)
        else: lo=(-half-thickness,-half-thickness,height);hi=(half+thickness,half+thickness,height+thickness)
        world.append(box(lo,hi,"HIVE_CEIL" if lo[2]==height else "HIVE_BLD"))
    # Server collision objects are exactly the source rectangles, not an approximation
    # inferred from the rendered Three.js geometry.
    manifest=[]
    for key,mat in [("buildings","HIVE_BLD"),("barriers","HIVE_GATE"),("props","HIVE_PROP")]:
        for i,source in enumerate(WORLD[key]):
            lo,hi=bounds(*source);world.append(box(lo,hi,mat))
            manifest.append({"group":key,"index":i,"source":source,"goldsrc":[lo,hi]})
    world.append("}")
    spawn=point(*WORLD["spawn"],1.1)
    world.append(entity("info_player_start",origin=" ".join(map(str,spawn)),angle=90))
    world.append(entity("info_player_deathmatch",origin=" ".join(map(str,spawn)),angle=90))
    # Colored district lighting; terminals have low non-solid markers and lights.
    for z in range(-36,37,12):
        for x in (-13,0,13):
            q=point(x,z,7.5)
            colors="175 206 220" if z<-21 else "249 198 139" if z<18 else "205 215 196"
            world.append(entity("light",origin=" ".join(map(str,q)),_light=colors+" 1200"))
    for i,(x,z) in enumerate(WORLD["terminals"]):
        q=point(x,z,1.7)
        world.append(entity("info_target",targetname=f"hive_terminal_{i+1}",origin=" ".join(map(str,q))))
        world.append(entity("light",origin=" ".join(map(str,q)),_light="113 229 186 220"))
    (directory/"hive_sector_07.map").write_text("\n".join(world)+"\n")
    (directory/"layout.json").write_text(json.dumps({"units_per_meter":UNITS_PER_METER,"axis":"x,-z,y","spawn":spawn,"obstacles":manifest},indent=2)+"\n")
    return manifest

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--tools",type=Path,help="Directory with pinned VHLT hlcsg, hlbsp, hlvis, hlrad")
    parser.add_argument("--output",type=Path,default=ROOT/"xash/.build")
    args=parser.parse_args()
    dest=args.output.resolve();generate(dest)
    if args.tools:
        for tool,flags in [("hlcsg",["-nowadtextures"]),("hlbsp",[]),("hlvis",["-fast"]),("hlrad",[])]:
            subprocess.run([str((args.tools/tool).resolve()),*flags,"hive_sector_07.map"],cwd=dest,check=True)
        print("BSP:",dest/"hive_sector_07.bsp")
if __name__=="__main__":main()

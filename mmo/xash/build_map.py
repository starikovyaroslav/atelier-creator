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
import random
import zlib
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
WORLD = json.loads((ROOT / "client/world.json").read_text())
RPG = json.loads((ROOT / "xash/view/rpg-layout.json").read_text())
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
    im=Image.new("RGB",(128,128),colors[0]); d=ImageDraw.Draw(im)
    rng=random.Random(zlib.crc32(name.encode()))
    if style=="floor":
        for y in range(0,128,32):
            for x in range(0,128,32):
                base=tuple(max(0,min(255,v+rng.randint(-8,8))) for v in colors[0]);d.rectangle((x+1,y+1,x+30,y+30),fill=base,outline=colors[1],width=1)
                for a,b in [(x+4,y+4),(x+27,y+27)]:d.point((a,b),fill=colors[2])
        d.line((0,63,127,63),fill=colors[2],width=2)
    elif style=="wall":
        for y in range(0,128,64):
            d.rectangle((1,y+1,126,y+62),outline=colors[1],width=3)
            for i in (6,121):
                for j in (y+6,y+57):d.ellipse((i-2,j-2,i+2,j+2),fill=colors[2])
            d.line((0,y+46,127,y+46),fill=colors[2],width=1)
        for _ in range(22):
            x=rng.randrange(128);y=rng.randrange(96);length=rng.randrange(8,45)
            d.line((x,y,x,min(127,y+length)),fill=tuple(max(0,v-14) for v in colors[0]),width=1)
    elif style=="mark":
        d.rectangle((6,6,121,121),outline=colors[1],width=4)
        d.line((40,60,88,60),fill=colors[2],width=6);d.line((64,36,64,84),fill=colors[2],width=6)
    elif style=="window":
        d.rectangle((5,3,122,124),fill=colors[1],outline=colors[2],width=2)
        d.rectangle((13,7,114,120),fill=colors[0])
        for x in range(20,120,27):d.rectangle((x,12,x+5,114),fill=colors[1])
    elif style=="hazard":
        for x in range(-128,256,48):d.polygon([(x,0),(x+20,0),(x+148,128),(x+128,128)],fill=colors[2])
    for _ in range(1400):
        x,y=rng.randrange(128),rng.randrange(128);pixel=im.getpixel((x,y));v=rng.randint(-12,12);d.point((x,y),fill=tuple(max(0,min(255,c+v)) for c in pixel))
    pal=im.quantize(colors=256); palette=bytes(pal.getpalette()[:768]).ljust(768,b"\0")
    levels=[pal.resize((128>>i,128>>i),Image.Resampling.NEAREST).tobytes() for i in range(4)]
    offsets=[]; offset=40
    for level in levels: offsets.append(offset); offset+=len(level)
    return pack("<16s6I",name.encode(),128,128,*offsets)+b"".join(levels)+pack("<H",256)+palette+b"\0\0"

def write_wad(path,rpg=False):
    textures=[
      ("HIVE_RT",((57,57,54),(33,34,34),(99,82,53)),"floor"),
      ("HIVE_MKT",((69,52,40),(38,33,30),(139,99,51)),"floor"),
      ("HIVE_MFR",((43,52,56),(28,35,41),(90,115,115)),"floor"),
      ("HIVE_BLD",((54,55,58),(31,35,39),(116,97,74)),"wall"),
      ("HIVE_GATE",((71,59,48),(38,40,40),(166,125,66)),"wall"),
      ("HIVE_PROP",((75,52,40),(38,37,37),(126,113,73)),"wall"),
      ("HIVE_TERM",((32,77,73),(109,156,135),(179,218,192)),"mark"),
      ("HIVE_CEIL",((25,26,28),(28,29,31),(30,31,32)),"plain"),
      ("HIVE_RIB",((46,40,36),(22,23,24),(104,84,55)),"wall"),
      ("HIVE_WIN",((32,50,48),(25,31,31),(94,113,97)),"window"),
      ("HIVE_STRIPE",((44,38,32),(23,24,24),(140,110,49)),"hazard")]
    if rpg:
        # Purposeful material / palette differences for the three districts.
        textures.extend([
            ("HIVE_MKT_W",((59,42,32),(31,25,22),(142,95,48)),"wall"),
            ("HIVE_GATE_W",((42,54,58),(23,32,36),(97,133,137)),"wall"),
            ("HIVE_MFR_W",((38,47,49),(20,29,31),(116,71,42)),"wall"),
            ("HIVE_TRN_W",((49,51,39),(27,31,27),(101,107,63)),"wall"),
            ("HIVE_WET",((34,48,49),(17,27,29),(61,91,91)),"floor"),
            ("HIVE_GRIME",((49,36,27),(22,23,23),(134,76,37)),"wall"),
        ])
    pos=12; chunks=[]; directory=[]
    for name,colors,style in textures:
        data=texture(name,colors,style); chunks.append(data)
        directory.append(pack("<iiiBBH16s",pos,len(data),len(data),67,0,0,name.encode()));pos+=len(data)
    path.write_bytes(pack("<4sii",b"WAD3",len(textures),pos)+b"".join(chunks)+b"".join(directory))

def generate(directory,authored_art=False,rpg=False):
    directory.mkdir(parents=True,exist_ok=True)
    write_wad(directory/"hive.wad",rpg)
    half=round(WORLD["size"]/2*UNITS_PER_METER)
    height=round((max(b[-1] for b in WORLD["buildings"])+6)*UNITS_PER_METER)
    thickness=32
    # Each district is a separate floor material, with contiguous boundaries.
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"message" "HIVE / SECTOR VII"','"wad" "hive.wad"']
    for z0,z1,mat in [(-43,-21,"HIVE_WET" if rpg else "HIVE_MFR"),(-21,18,"HIVE_MKT"),(18,43,"HIVE_RT")]:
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
            lo,hi=bounds(*source)
            district_mat=mat
            if rpg and key=="buildings":
                z=source[1];district_mat="HIVE_MFR_W" if z<-21 else "HIVE_GATE_W" if z<-7 else "HIVE_MKT_W" if z<18 else "HIVE_TRN_W"
            world.append(box(lo,hi,"CLIP" if authored_art and (key=="props" or (key=="barriers" and source[1]==-19)) else district_mat))
            manifest.append({"group":key,"index":i,"source":source,"goldsrc":[lo,hi]})
    if rpg:
        # Three small explorable, open-sided industrial workstations. The same
        # rectangles are checked by the local campaign movement/camera rules.
        for i,source in enumerate(RPG["colliders"]):
            lo,hi=bounds(*source);world.append(box(lo,hi,"HIVE_GATE_W" if source[1]<-7 else "HIVE_TRN_W"))
            manifest.append({"group":"campaign_workstation","index":i,"source":source,"goldsrc":[lo,hi]})
    world.append("}")
    if authored_art:
        # Raised original gantry locations from gothic.js. Keep these details
        # non-solid, since the source server only defines ground collisions.
        details=['{','"classname" "func_illusionary"']
        def detail(x,z,w,d,y,h,tex):
            lo=point(x-w/2,z+d/2,y);hi=point(x+w/2,z-d/2,y+h)
            details.append(box(lo,hi,tex))
        for z,y,w in [(20,9.5,34),(-3,12.6,34),(-30,13.3,29)]:
            detail(0,z,w,3.2,y-.42,.84,"HIVE_BLD")
            detail(0,z,w,3.4,y+.56,.18,"HIVE_GATE")
            for side in [-1,1]:
                for x in range(-int(w/2)+1,int(w/2),3):
                    detail(x,z+side*1.7,.16,.16,y+.55,1.12,"HIVE_GATE")
                detail(0,z+side*1.7,w,.18,y+1.6,.2,"HIVE_BLD")
        for sign in [-1,1]:
            for y,d in [(5.5,.65),(6.35,.35),(7.1,.28)]:
                detail(sign*11.1,0,d,71,y-d/2,d,"HIVE_PROP")
        # Repeating facade ribs and cornices, as in the source world renderer.
        # Their collision is still solely the canonical rectangular building.
        for x,z,w,d,h in WORLD["buildings"]:
            inward=x+w/2+.09 if x<0 else x-w/2-.09
            for y in range(4,int(h)-1,5):
                detail(x,z,w+.22,d+.22,y,.24,"HIVE_RIB")
                for longitudinal in range(-int(d/2)+1,int(d/2),3):
                    detail(inward,z+longitudinal,.18,.9,y+.55,2.65,"HIVE_WIN")
            for longitudinal in range(-int(d/2)+1,int(d/2),4):
                detail(inward,z+longitudinal,.22,.27,2.4,max(3,h-3),"HIVE_RIB")
            detail(x,z,w+.30,d+.30,h-.40,.4,"HIVE_RIB")
            detail(x,z,w*.64,d*.7,h,2.6,"HIVE_RIB")
        for x in [-4.3,4.3]:
            detail(x,0,.35,78,.02,.025,"HIVE_STRIPE")

        if rpg:
            for x,z,w,d,y,h in RPG["canopies"]:
                detail(x,z,w,d,y,h,"HIVE_RIB")
                detail(x,z+d/2,w,.12,y-.18,.16,"HIVE_STRIPE")
            # Localized overhead ducts / awnings and recessed wall plating; all
            # decorative brushes remain non-solid so they cannot break the quest routes.
            for side in (-1,1):
                for z in (9,15,21):
                    detail(side*7.1,z,2.6,3.3,3.5,.18,"HIVE_GRIME")
                    detail(side*7.1,z-1.5,2.8,.2,3.25,.45,"HIVE_GATE")
                for z in (-25,-32,-38):
                    detail(side*5.6,z,.8,5.2,5.3,.65,"HIVE_MFR_W")
                    detail(side*5.6,z,.85,.35,3.9,1.5,"HIVE_GRIME")
                for z in (-10,-16):
                    detail(side*4.5,z,.26,.26,2.7,4.5,"HIVE_GATE_W")
        details.append("}")
        world.extend(details)
    spawn=point(*WORLD["spawn"],1.1)
    world.append(entity("info_player_start",origin=" ".join(map(str,spawn)),angle=90))
    world.append(entity("info_player_deathmatch",origin=" ".join(map(str,spawn)),angle=90))
    # Colored district lighting; terminals have low non-solid markers and lights.
    for z in range(-36,37,12):
        for x in (-13,0,13):
            q=point(x,z,7.5)
            colors="175 206 220" if z<-21 else "249 198 139" if z<18 else "205 215 196"
            if rpg:
                colors="107 157 159" if z<-21 else "166 209 223" if z<-7 else "239 175 103" if z<18 else "172 188 142"
                intensity=260 if z<-21 else 440 if z<-7 else 510 if z<18 else 360
            else:intensity=720
            world.append(entity("light",origin=" ".join(map(str,q)),_light=colors+" "+str(intensity)))
    if authored_art:
        for x,z,y,col in [(-7.9,8,4.6,"255 168 80"),(7.9,8,4.6,"80 213 191"),(-7.8,-10,4.6,"102 195 184"),(7.8,-10,4.6,"255 159 80"),(-3.9,-18,3.6,"255 158 84"),(3.9,-18,3.6,"255 158 84"),(0,20,9,"255 168 80"),(0,-30,12,"255 137 75")]:
            world.append(entity("light",origin=" ".join(map(str,point(x,z,y))),_light=col+(" 390" if rpg else " 650")))
    for i,(x,z) in enumerate(WORLD["terminals"]):
        q=point(x,z,1.7)
        world.append(entity("info_target",targetname=f"hive_terminal_{i+1}",origin=" ".join(map(str,q))))
        world.append(entity("light",origin=" ".join(map(str,q)),_light="113 229 186 220"))
    (directory/("hive_sector_07_rpg.map" if rpg else "hive_sector_07_art.map" if authored_art else "hive_sector_07.map")).write_text("\n".join(world)+"\n")
    (directory/"layout.json").write_text(json.dumps({"units_per_meter":UNITS_PER_METER,"axis":"x,-z,y","spawn":spawn,"obstacles":manifest},indent=2)+"\n")
    return manifest

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--tools",type=Path,help="Directory with pinned VHLT hlcsg, hlbsp, hlvis, hlrad")
    parser.add_argument("--output",type=Path,default=ROOT/"xash/.build")
    parser.add_argument("--authored-art",action="store_true",help="Use invisible prop collision brushes and original native Studio models")
    parser.add_argument("--rpg",action="store_true",help="Campaign-only atmospheric map variant")
    args=parser.parse_args()
    if args.rpg: args.authored_art=True
    dest=args.output.resolve();
    if args.authored_art and not (dest/"art/manifest.json").is_file():raise FileNotFoundError("Run node mmo/xash/build_art.mjs first")
    generate(dest,args.authored_art,args.rpg)
    map_name="hive_sector_07_rpg" if args.rpg else "hive_sector_07_art" if args.authored_art else "hive_sector_07"
    if args.tools:
        for tool,flags in [("hlcsg",["-nowadtextures"]),("hlbsp",[]),("hlvis",["-fast"]),("hlrad",[])]:
            subprocess.run([str((args.tools/tool).resolve()),*flags,map_name+".map"],cwd=dest,check=True)
        print("BSP:",dest/(map_name+".bsp"))
if __name__=="__main__":main()

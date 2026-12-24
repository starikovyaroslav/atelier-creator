"""Author a tiny debugging font for the original game directory.
Uses Pillow's bundled open default font, no Valve console texture.
"""
import argparse
import math
from pathlib import Path
from struct import pack
from PIL import Image, ImageDraw, ImageFont

def make(out):
    out.mkdir(parents=True, exist_ok=True)
    image=Image.new('L',(128,128),0)
    draw=ImageDraw.Draw(image)
    font=ImageFont.load_default(size=8)
    for i in range(32,127):
        x,y=(i%16)*8,(i//16)*8
        draw.text((x,y-1),chr(i),font=font,fill=220)
    raw=image.tobytes()
    (out/'conchars.lmp').write_bytes(raw)
    # WAD3 directory entry QPIC. The original debug glyphs are raw 128²
    # conchars as accepted by Xash's legacy LMP loader.
    entry=pack('<iiiBBH16s',12,len(raw),len(raw),66,0,0,b'conchars')
    (out/'gfx.wad').write_bytes(pack('<4sii',b'WAD3',1,12+len(raw))+raw+entry)
    # Dormant legacy SDK HUD requires a sprite index even when the web
    # game draws its own HUD. Author a 128² numeric atlas. All unrelated
    # legacy gameplay icon entries point to an empty 12×16 cell.
    size=128; cell_w=12; cell_h=16
    hud=Image.new('L',(size,size),0); d=ImageDraw.Draw(hud)
    font=ImageFont.load_default(size=13)
    for i in range(10):d.text((i*cell_w,0),str(i),font=font,fill=255)
    head=pack('<4siiifiiifi',b'IDSP',2,2,2,math.hypot(size,size)/2,size,size,1,0.,0)
    frame=pack('<iiiii',0,-size//2,size//2,size,size)
    (out/'hive_hud.spr').write_bytes(head+pack('<H',256)+bytes([225,207,162])*256+frame+hud.tobytes())
    names=[f'number_{i}' for i in range(10)]+[f'bucket{i}' for i in range(1,6)]+[
        'selection','suit_empty','suit_full','d_skull','title_half','title_life',
        'flash_empty','flash_full','flash_beam','cross','dmg_bio']+[f'dmg_unused_{i}' for i in range(12)]
    rows=[]
    for res in (320,640):
        for i,name in enumerate(names):
            x,y=(i*cell_w,0) if i<10 else (0,cell_h)
            rows.append(f'{name} {res} hive_hud {x} {y} {cell_w} {cell_h}')
    (out/'hud.txt').write_text(str(len(rows))+'\n'+'\n'.join(rows)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('output',type=Path);make(a.parse_args().output)

"""Author a tiny debugging font for the original game directory.
Uses Pillow's bundled open default font, no Valve console texture.
"""
import argparse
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
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('output',type=Path);make(a.parse_args().output)

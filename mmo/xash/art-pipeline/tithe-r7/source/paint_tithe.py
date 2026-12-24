"""Original procedural material/typographic artwork for native Tithe models.
No external image assets. Uses locally installed libre DejaVu Sans fonts.
"""
from PIL import Image,ImageDraw,ImageFont
import json,sys,math,random
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def fit(t,maxw,size,path=font):
 while size>9 and ImageFont.truetype(path,size).getlength(t)>maxw:size-=1
 return ImageFont.truetype(path,size)
def text(d,xy,t,maxw,size,color,path=font,anchor='mt'):
 d.text(xy,t,fill=color,font=fit(t,maxw,size,path),anchor=anchor)
def texture(q):
 w,h=q['width'],q['height'];kind=q['kind'];im=Image.new('RGBA',(w,h),(0,0,0,255));d=ImageDraw.Draw(im)
 if kind=='material':
  rgb=q['rgb'];rng=random.Random(q['seed']);pix=im.load()
  for y in range(h):
   for x in range(w):
    delta=rng.randint(-6,6)+int(3*math.sin(x*.31)+2*math.cos(y*.25))
    if x in (0,w-1) or y in (0,h-1):delta-=13
    elif x==1 or y==1:delta+=9
    pix[x,y]=tuple(max(0,min(255,c+delta)) for c in rgb)+(255,)
  for _ in range(10):
   x=rng.randrange(4,w-4);y=rng.randrange(4,h-4)
   d.line((x,y,min(w-2,x+rng.randint(1,8)),y),fill=tuple(max(0,c-12) for c in rgb)+(255,),width=1)
 elif kind=='plate':
  scheme=q.get('scheme','amber');fg={'amber':(235,188,115,255),'mint':(171,231,193,255),'red':(239,128,100,255),'neutral':(224,220,192,255)}[scheme]
  bg=(21,27,27,255);im.paste(bg,(0,0,w,h));d=ImageDraw.Draw(im)
  d.rectangle((3,3,w-4,h-4),outline=(99,90,66,255),width=2)
  d.line((11,8,w-12,8),fill=fg,width=2);d.line((11,h-9,w-12,h-9),fill=fg,width=2)
  for x in [9,w-10]:
   for y in [10,h-11]:d.ellipse((x-2,y-2,x+2,y+2),fill=(160,123,72,255))
  text(d,(w/2,15),q['lines'][0],w-30,39,fg)
  d.line((16,65,w-17,65),fill=(100,106,92,255),width=1)
  text(d,(w/2,77),q['lines'][1],w-28,22,(218,220,199,255),mono)
 elif kind=='dial':
  im.paste((19,25,26,255),(0,0,w,h));d=ImageDraw.Draw(im)
  cx,cy=w/2,h/2;radius=min(w,h)*.42
  d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=(37,44,43,255),outline=(196,155,88,255),width=3)
  for i in range(16):
   ang=math.radians(145-i*10);a=radius*(.79 if i%5==0 else .88);b=radius*.98
   d.line((cx+a*math.cos(ang),cy-a*math.sin(ang),cx+b*math.cos(ang),cy-b*math.sin(ang)),fill=(227,207,146,255),width=2 if i%5==0 else 1)
  d.ellipse((cx-5,cy-5,cx+5,cy+5),fill=(173,135,80,255))
  text(d,(41,34),'0',45,20,(160,224,184,255))
  text(d,(w-41,34),'1.00',72,19,(240,200,124,255))
  text(d,(w-30,95),'1.5',45,15,(170,172,146,255))
  text(d,(cx,h-34),'НОРМА',w-30,17,(208,211,188,255),mono)
 elif kind=='paper':
  rng=random.Random(q.get('seed',4));im.paste((193,183,148,255),(0,0,w,h));pix=im.load()
  for y in range(h):
   for x in range(w):
    a=rng.randrange(-4,5);pix[x,y]=(max(0,193+a),max(0,183+a),max(0,148+a),255)
  d=ImageDraw.Draw(im);d.rectangle((5,5,w-6,h-6),outline=(105,91,62,255),width=1)
  text(d,(w/2,12),q['lines'][0],w-22,27,(39,39,32,255))
  d.line((12,51,w-13,51),fill=(90,77,52,255),width=2)
  for i,t in enumerate(q['lines'][1:]):text(d,(w/2,59+i*24),t,w-22,20,(55,49,35,255),mono)
  for y in range(139,h-11,13):d.line((13,y,w-14,y),fill=(128,114,82,255),width=1)
 elif kind=='stripe':
  im.paste((43,41,31,255),(0,0,w,h));d=ImageDraw.Draw(im)
  for i in range(-h,w+h,14):d.polygon([(i,0),(i+7,0),(i+h+7,h),(i+h,h)],fill=(152,111,53,255))
 elif kind=='lamp':
  im.paste((*q['rgb'],255),(0,0,w,h));d=ImageDraw.Draw(im)
  d.rectangle((0,0,w-1,h-1),outline=tuple(max(0,c-40) for c in q['rgb'])+(255,),width=1)
 return im
if __name__=='__main__':
 q=json.loads(sys.argv[1]);sys.stdout.buffer.write(texture(q).tobytes())

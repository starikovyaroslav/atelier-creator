"""Prove A/B normal response to light at identical fixed camera/720x480.
Requires images from HIVE_P1_MODE=normals. The diagnostic swatch is LAB_PAINT;
this metric does not measure "AAA quality" or GPU performance."""
import argparse,json
from pathlib import Path
from statistics import mean
from PIL import Image
parser=argparse.ArgumentParser();parser.add_argument('artifacts',type=Path);args=parser.parse_args()
# Fixed camera and source map: crop the paint swatch, exclude chrome/HUD.
roi=(190,210,315,340)
def pixels(name):
    im=Image.open(args.artifacts/(name+'.png')).convert('RGB')
    assert im.size==(720,480), im.size
    return list(im.crop(roi).getdata())
def signed(side):
    return [sum(a)/3-sum(b)/3 for a,b in zip(pixels('normal-'+side),pixels('flat-'+side))]
left,right=signed('left'),signed('right')
report={'left_mean_abs':mean(map(abs,left)),'right_mean_abs':mean(map(abs,right)),
        'light_response_mean_abs':mean(abs(a-b) for a,b in zip(left,right)),
        'opposite_sign_fraction':mean(a*b<-1 for a,b in zip(left,right))}
assert report['left_mean_abs']>3 and report['right_mean_abs']>1, report
assert report['light_response_mean_abs']>4 and report['opposite_sign_fraction']>.15, report
print(json.dumps(report,indent=2))

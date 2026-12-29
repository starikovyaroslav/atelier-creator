"""Deterministic stdlib tests. Usage: python test_recipe.py ORIGINAL_BSP [EXACT_TESTED_BSP]."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('r55d_package', HERE.parents[1]/'vox_r55d_light_package.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
original = Path(sys.argv[1]).read_bytes()
recipe = (HERE/'signed-luxel-deltas.json').read_bytes()
records = m.load_recipe(recipe)
expected = m.transform(original, recipe)
results = []

def check(name, condition):
    if not condition:
        raise AssertionError(name)
    results.append(name)

def reject(name, fn):
    try:
        fn()
    except (ValueError, OSError):
        results.append(name)
    else:
        raise AssertionError('not rejected: '+name)

def varied(index, row):
    r=copy.deepcopy(records);r[index]=row;return r

check('exact result SHA', m.digest(expected)==m.RESULT_SHA)
if len(sys.argv)>2:
    check('actual tested BSP byte equality',expected==Path(sys.argv[2]).read_bytes())
check('deterministic repeat',m.transform(original,recipe)==expected)
check('outside span equality',expected[:m.START]==original[:m.START] and expected[m.END:]==original[m.END:])
check('exact changed count',sum(a!=b for a,b in zip(original,expected))==m.CHANGED_BYTES)
reject('wrong source length',lambda:m.transform(original[:-1],recipe))
reject('wrong source hash',lambda:m.transform(bytes([original[0]^1])+original[1:],recipe))
reject('second application forbidden',lambda:m.transform(expected,recipe))
reject('wrong recipe length',lambda:m.transform(original,recipe+b' '))
reject('wrong recipe hash',lambda:m.transform(original,bytes([recipe[0]^1])+recipe[1:]))
reject('wrong recipe type',lambda:m.load_recipe(bytearray(recipe)))
reject('wrong original type',lambda:m.transform(bytearray(original),recipe))
reject('wrong record count',lambda:m.validate_records(records[:-1]))
reject('malformed row',lambda:m.validate_records(varied(0,[0,1,2])))
reject('boolean is not integer',lambda:m.validate_records(varied(0,[True,0,0,-1])))
reject('float is not integer',lambda:m.validate_records(varied(0,[float(records[0][0]),0,0,-1])))
reject('negative index',lambda:m.validate_records(varied(0,[-1,0,0,-1])))
reject('index beyond extent',lambda:m.validate_records(varied(-1,[m.N_LUXELS,0,0,-1])))
reject('duplicate index',lambda:m.validate_records(varied(1,records[0])))
reject('unsorted index',lambda:m.validate_records([records[1],records[0],*records[2:]]))
reject('positive delta',lambda:m.validate_records(varied(0,[records[0][0],0,0,1])))
reject('oversize negative delta',lambda:m.validate_records(varied(0,[records[0][0],0,0,-39])))
reject('all zero delta',lambda:m.validate_records(varied(0,[records[0][0],0,0,0])))
# Independent bounds checks in pure mapper, deliberately malformed source RGB. Normal transform rejects these sooner by SHA.
idx=records[0][0]; offset=m.START+idx*3
bad=bytearray(original);bad[offset:offset+3]=bytes(3)
reject('underflow fails without clamp',lambda:m.apply_records(bytes(bad),records))
bad=bytearray(original);bad[offset:offset+3]=bytes([-d for d in records[0][1:]])
reject('black fails without workaround',lambda:m.apply_records(bytes(bad),records))
bad=bytearray(original);bad[offset:offset+3]=bytes([255,255,255])
reject('above allowed light range rejected',lambda:m.apply_records(bytes(bad),records))
with tempfile.TemporaryDirectory(prefix='r55d-recipe-test-') as tmp:
    root=Path(tmp);source=root/'original.bsp';source.write_bytes(original)
    out=root/'pack';target=out/m.RELATIVE_MAP;target.parent.mkdir(parents=True);shutil.copy2(source,target)
    check('actual packaging helper output SHA',m.apply_vox_r55d_light_to_output(out,source)==m.RESULT_SHA)
    check('packaged copy exact and original untouched',target.read_bytes()==expected and source.read_bytes()==original)
    reject('repeated package transform',lambda:m.apply_vox_r55d_light_to_output(out,source))
    target.unlink();target.hardlink_to(source)
    reject('original hardlinked target',lambda:m.apply_vox_r55d_light_to_output(out,source))
    target.unlink();shutil.copy2(source,target);other=root/'other.bsp';other.hardlink_to(target)
    reject('shared target inode',lambda:m.apply_vox_r55d_light_to_output(out,source))
    other.unlink();target.unlink();target.symlink_to(source)
    reject('target symlink',lambda:m.apply_vox_r55d_light_to_output(out,source))
    target.unlink();shutil.copy2(source,target);symsource=root/'symsource.bsp';symsource.symlink_to(source)
    reject('source symlink',lambda:m.apply_vox_r55d_light_to_output(out,symsource))
    alias=root/'symlink-dir';alias.symlink_to(out,target_is_directory=True)
    reject('output ancestor symlink',lambda:m.apply_vox_r55d_light_to_output(alias,source))
    reject('source equals target',lambda:m.apply_vox_r55d_light_to_output(out,target))
    target.write_bytes(original[:-1]);reject('wrong fresh target',lambda:m.apply_vox_r55d_light_to_output(out,source))
    check('original remained unchanged after adverse tests',source.read_bytes()==original)
print(json.dumps({'pass':len(results),'checks':results,'result':m.digest(expected),'recipe':m.digest(recipe)},indent=2))

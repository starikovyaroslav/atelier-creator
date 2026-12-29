"""Package the exact R55d authored traced luxel delta, never mutable game sources."""
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import struct
import tempfile

ORIGINAL_SHA = 'd5a5b3a53df83983b08ec2d986f6c7d958782dd1a2669bddd00e85bda90e7cc4'
RESULT_SHA = '3ba5331074ac0a23253f3974780af5dc6ed8f12f50d9e77355145651d04a6e3c'
RECIPE_SHA = '93dcfc4df2a100d4c2f85db91f5ad67ebb2310da9d0dfeb2631638572846726e'
MAP_BYTES = 426508
START, END, TAIL = 97348, 282775, 147
N_LUXELS = 61809
N_RECORDS = 2389
RECIPE_BYTES = 38672
CHANGED_BYTES = 3754
RECIPE = Path(__file__).resolve().parent / 'art-pipeline/vox-r55d-light/signed-luxel-deltas.json'
RELATIVE_MAP = Path('xash/worlds/hive/vox/hive_vox.bsp')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def validate_records(records):
    require(type(records) is list and len(records) == N_RECORDS, 'R55d recipe record count')
    previous = -1
    for row in records:
        require(type(row) is list and len(row) == 4 and all(type(v) is int for v in row), 'R55d recipe integer row')
        luxel, *delta = row
        require(previous < luxel < N_LUXELS, 'R55d recipe unsorted, duplicate or out of range')
        require(all(-38 <= v <= 0 for v in delta) and any(delta), 'R55d recipe signed delta range')
        previous = luxel


def load_recipe(raw):
    require(type(raw) is bytes and len(raw) == RECIPE_BYTES and digest(raw) == RECIPE_SHA, 'R55d recipe hash/length')
    records = json.loads(raw)
    validate_records(records)
    require((json.dumps(records, separators=(',', ':')) + '\n').encode('ascii') == raw, 'R55d canonical recipe')
    return records


def apply_records(original, records):
    """Strict pure mapping; no clipping or black. Full-file output hash enforced by transform."""
    validate_records(records)
    changed = bytearray(original)
    for i, *delta in records:
        offset = START + 3*i
        require(START <= offset and offset + 3 <= END, 'R55d referenced span bounds')
        rgb = [changed[offset+j] + d for j, d in enumerate(delta)]
        require(all(0 <= v <= 188 for v in rgb) and max(rgb)>0, 'R55d invalid computed RGB')
        changed[offset:offset+3] = bytes(rgb)
    return bytes(changed)


def transform(original, recipe):
    require(type(original) is bytes and len(original) == MAP_BYTES and digest(original) == ORIGINAL_SHA, 'R55d original map hash/length')
    require(struct.unpack_from('<i', original)[0] == 30, 'R55d original BSP30')
    require(struct.unpack_from('<ii', original, 4+8*8) == (START, END-START+TAIL), 'R55d original lighting lump')
    require(END-START == 3*N_LUXELS and original[END:END+TAIL] == bytes(TAIL), 'R55d original light allocation/tail')
    records = load_recipe(recipe)
    result = apply_records(original, records)
    require(len(result) == len(original) and result[:START] == original[:START] and result[END:] == original[END:], 'R55d outside referenced span')
    require(sum(a != b for a,b in zip(original,result)) == CHANGED_BYTES, 'R55d changed-byte count')
    require(digest(result) == RESULT_SHA, 'R55d expected result SHA')
    reverse = bytearray(result)
    for i,*delta in records:
        for j,d in enumerate(delta):
            reverse[START+3*i+j] -= d
    require(reverse == original, 'R55d reverse exact original')
    return result


def no_symlink_path(path):
    """Reject symlinks in path or ancestors, not merely final basename."""
    path = Path(os.path.abspath(path))
    for item in (path, *path.parents):
        require(not item.is_symlink(), 'R55d symlink path')
    return path


def apply_vox_r55d_light_to_output(out, source):
    """Transform only the packaged fresh copy, after old R41/R52 original map gates."""
    out = no_symlink_path(out)
    source = no_symlink_path(source)
    target = no_symlink_path(out/RELATIVE_MAP)
    require(out.is_dir(), 'R55d output directory')
    si, ti = source.stat(), target.stat()
    require(stat.S_ISREG(si.st_mode) and stat.S_ISREG(ti.st_mode), 'R55d regular map files')
    require(not source.samefile(target) and ti.st_nlink == 1, 'R55d source alias or shared output inode')
    original = source.read_bytes()
    require(target.read_bytes() == original, 'R55d fresh output is not exact source copy')
    recipe_path = no_symlink_path(RECIPE)
    require(recipe_path.is_file(), 'R55d recipe missing')
    result = transform(original, recipe_path.read_bytes())
    # Atomic replacement of the uniquely owned fresh output only; never edit a source inode.
    fd, temp = tempfile.mkstemp(prefix='.r55d-', suffix='.bsp', dir=target.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(result)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(temp, stat.S_IMODE(ti.st_mode))
        latest = target.lstat()
        require((latest.st_dev, latest.st_ino, latest.st_nlink) == (ti.st_dev,ti.st_ino,1) and target.read_bytes() == original, 'R55d output changed during transform')
        require(source.read_bytes() == original, 'R55d original changed during transform')
        os.replace(temp, target)
        require(target.read_bytes() == result and source.read_bytes() == original, 'R55d post-write source/output verification')
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
    return RESULT_SHA

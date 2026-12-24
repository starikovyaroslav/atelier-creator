"""Inspect actual BSP entity lump: the production-style story path cannot
reuse the lab's development button. Native in-browser collision is separate."""
import argparse,re,struct
from pathlib import Path

def entities(path):
    b=Path(path).read_bytes()
    version,offset,length=struct.unpack_from('<iii',b,0)
    if version!=30 or offset<124 or length<1 or offset+length>len(b):raise ValueError('Invalid native BSP')
    raw=b[offset:offset+length].decode('ascii').strip('\0')
    return [dict(re.findall(r'"([^"]+)"\s+"([^"]*)"',record)) for record in re.findall(r'\{([^{}]+)\}',raw)]

def check(lab,story):
    le,se=entities(lab),entities(story)
    assert any(e.get('classname')=='func_button' and e.get('target')=='hive_shift_graybox_gate' for e in le)
    assert not any(e.get('classname')=='func_button' for e in se)
    assert len([e for e in se if e.get('classname')=='func_door' and e.get('targetname')=='hive_shift_story_gate'])==1
    assert not any(e.get('target')=='hive_shift_story_gate' for e in se)
    print('Story gate has a native door but no map-button/target bypass.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('lab');p.add_argument('story');a=p.parse_args();check(a.lab,a.story)

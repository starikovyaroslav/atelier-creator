import json
import math
import struct
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from server import WORLD,clear
from quests import QUESTS
from npcs import npc_roster
from build_map import point,bounds,generate,UNITS_PER_METER

class LayoutChecks(unittest.TestCase):
    def test_projection_matches_server_obstacles(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d); obstacles=generate(out)
            self.assertEqual(len(obstacles),sum(len(WORLD[k]) for k in ('buildings','barriers','props')))
            for item in obstacles:
                source=WORLD[item['group']][item['index']]
                self.assertEqual(item['source'],source)
                x,z,w,depth,h=source
                lo,hi=item['goldsrc']
                for actual,expected in zip((*lo,*hi),(*[x-w/2,-(z+depth/2),0],*[x+w/2,-(z-depth/2),h])):
                    self.assertLessEqual(abs(actual/UNITS_PER_METER-expected),.5/UNITS_PER_METER+1e-9)
                self.assertFalse(clear(x,z))
            self.assertTrue((out/'hive_sector_07.map').is_file())
            wad=(out/'hive.wad').read_bytes()
            self.assertEqual(wad[:4],b'WAD3')
            self.assertEqual(struct.unpack_from('<i',wad,4)[0],11)
    def test_targets_and_path_reachable_in_source(self):
        self.assertTrue(clear(*WORLD['spawn']))
        self.assertTrue(all(clear(0,z) for z in range(-39,40)))
        for quest in QUESTS:
            for step in quest['steps']:
                self.assertTrue(clear(step['x'],step['z']),step['name'])
        for n in npc_roster()['npcs']:
            self.assertTrue(clear(n['x'],n['z']),n['id'])
    def test_compiled_file_if_built(self):
        file=Path(__file__).resolve().parent/'.build/hive_sector_07.bsp'
        if not file.exists():self.skipTest('compile BSP with build_map.py first')
        bsp=file.read_bytes()
        self.assertEqual(struct.unpack_from('<i',bsp)[0],30)
        lumps=[struct.unpack_from('<ii',bsp,4+8*i) for i in range(15)]
        for offset,length in lumps:self.assertLessEqual(offset+length,len(bsp))
        entity_off,entity_len=lumps[0];entities=bsp[entity_off:entity_off+entity_len]
        self.assertIn(b'"classname" "info_player_start"',entities)
        self.assertIn(b'"classname" "info_player_deathmatch"',entities)
        self.assertIn(b'hive_terminal_1',entities)
        for i in (1,2,3,5,6,7,8,9,10,14):self.assertGreater(lumps[i][1],0)

class RPGLayoutChecks(unittest.TestCase):
    def test_rpg_colliders_and_map_variant(self):
        from build_map import RPG
        with tempfile.TemporaryDirectory() as d:
            out=Path(d); manifest=generate(out,authored_art=True,rpg=True)
            extra=[item for item in manifest if item['group']=='campaign_workstation']
            self.assertEqual(len(extra),len(RPG['colliders']))
            self.assertEqual([item['source'] for item in extra],RPG['colliders'])
            for item in extra:
                self.assertEqual(tuple(map(tuple,item['goldsrc'])),bounds(*item['source']))
            self.assertTrue((out/'hive_sector_07_rpg.map').is_file())
            self.assertGreater(struct.unpack_from('<i',(out/'hive.wad').read_bytes(),4)[0],11)

if __name__=='__main__':unittest.main()

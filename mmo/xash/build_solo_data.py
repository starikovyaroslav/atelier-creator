"""Export canonical authored quests/NPCs from the original Hive Python modules."""
import json, sys
from pathlib import Path
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from quests import QUESTS, RANGE as QUEST_RANGE
from npcs import NPCS, RANGE as NPC_RANGE

data = {'quests': QUESTS, 'npcs': NPCS, 'questRange': QUEST_RANGE, 'npcRange': NPC_RANGE}
path = root / 'view' / 'solo-data.json'
encoded = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
if '--check' in sys.argv:
    assert path.read_text(encoding='utf-8') == encoded, 'Solo quest data drifted from original'
else:
    path.write_text(encoded, encoding='utf-8')

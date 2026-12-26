"""Apply one import and one Shift-only mount hook on exact parent source.
No other loader path, transport, quest or game state changes.
"""
import argparse,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True);p.add_argument('--parent-sha',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();b=a.parent.read_bytes();assert hashlib.sha256(b).hexdigest()==a.parent_sha and not a.out.exists();s=b.decode();needle="import {loadAtriumFx} from './atrium-fx.mjs';";assert s.count(needle)==1;s=s.replace(needle,needle+"\nimport {loadAuthorityScatter} from './authority-scatter.mjs';");needle='if(shiftArtRequested){[shiftHero]=await Promise.all([loadShiftHero(fs),loadAtriumFx(fs)]);';assert s.count(needle)==1;s=s.replace(needle,needle+"if(params.get('reconstructionFx')==='1')await loadAuthorityScatter(fs);");a.out.write_text(s);print(hashlib.sha256(s.encode()).hexdigest())

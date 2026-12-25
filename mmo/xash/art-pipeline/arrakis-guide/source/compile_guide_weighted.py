import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'clerk-rigid-next/mmo/xash/art-pipeline'))
import compile_worker_weighted as compiler
# Explicit role-local alternate source; globally unchanged native ABI.
compiler.MAPPING=[(name,'Rocketbox_Female_Walk_Neutral',loop) if name=='walk' else (name,clip,loop) for name,clip,loop in compiler.MAPPING]
compiler.compile(Path(sys.argv[1]),Path(sys.argv[2]),True)

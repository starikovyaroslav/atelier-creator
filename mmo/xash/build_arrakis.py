#!/usr/bin/env python3
'''Current native Arrakis environment R5. Exact pinned CC0 source inputs
are retrieved and checked by fetch_arrakis_r5_assets.py. CLI compatibility:
--output PATH [--tools VHLT_BIN_DIR]; optional --assets PATH override.
'''
from pathlib import Path
import sys
from build_arrakis_r5 import main
if __name__=='__main__':
 if '--assets' not in sys.argv and not any(s.startswith('--assets=') for s in sys.argv):
  from fetch_arrakis_r5_assets import acquire
  assets=Path(__file__).resolve().parent/'.build/arrakis-r5-source-assets'
  acquire(assets);sys.argv+=['--assets',str(assets)]
 main()

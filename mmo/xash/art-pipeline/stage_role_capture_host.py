#!/usr/bin/env python3
"""Make a capture-only host using the current repository's NPC presets.

The recovered runtime candidate may have older browser editor assets. Don't
modify it or capture synthesized fallback shapes. The capture host is not a
release candidate and its release inventory is intentionally not published.
"""
import argparse, hashlib, pathlib, shutil

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate',type=pathlib.Path)
    parser.add_argument('output',type=pathlib.Path)
    args=parser.parse_args()
    repo=pathlib.Path(__file__).resolve().parents[3]
    source=repo/'mmo/client/npc-appearance.js'
    raw=source.read_bytes()
    assert all(role.encode() in raw for role in ('shift-guard','shift-witness','shift-ration'))
    assert (args.candidate/'assets/v10/npc-appearance.js').is_file()
    assert (args.candidate/'atelier/v10/src/scene.mjs').is_file()
    for path in ('npc-costumes.js','npc-materials.js'):
        assert (args.candidate/'assets/v10'/path).read_bytes()==(repo/'mmo/client'/path).read_bytes(), f'Capture host {path} drift'
    assert (args.candidate/'atelier/v10/src/state.mjs').read_bytes()==(repo/'src/state.mjs').read_bytes(), 'Capture state validator drift'
    shutil.copytree(args.candidate,args.output)
    target=args.output/'assets/v10/npc-appearance.js'
    target.write_bytes(raw)
    assert target.read_bytes()==raw
    (args.output/'shift-lab-manifest.json').unlink()
    print('Capture-only preset SHA256:',hashlib.sha256(raw).hexdigest())
if __name__=='__main__':
    main()

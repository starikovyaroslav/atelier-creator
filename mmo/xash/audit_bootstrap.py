"""Read-only inventory of a local lawfully supplied demo fixture.
Never extract or publish the archive. Summarize resource classes and sizes."""
import argparse,collections,json
from pathlib import Path
import zipfile
parser=argparse.ArgumentParser();parser.add_argument('archive',type=Path);args=parser.parse_args()
groups=collections.defaultdict(lambda:{'count':0,'raw_bytes':0,'compress_bytes':0})
with zipfile.ZipFile(args.archive) as archive:
    for item in archive.infolist():
        if item.is_dir():continue
        parts=item.filename.split('/')
        key='/'.join(parts[:2]) if len(parts)>2 else ('root-config' if len(parts)==2 else 'other')
        group=groups[key];group['count']+=1;group['raw_bytes']+=item.file_size;group['compress_bytes']+=item.compress_size
print(json.dumps({'archive_bytes':args.archive.stat().st_size,'total_files':sum(g['count'] for g in groups.values()),'total_raw_bytes':sum(g['raw_bytes'] for g in groups.values()),'classes':dict(sorted(groups.items(),key=lambda kv:-kv[1]['raw_bytes']))},indent=2))

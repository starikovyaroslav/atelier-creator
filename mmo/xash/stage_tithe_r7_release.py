#!/usr/bin/env python3
"""After 3 actual branch receipts only: add ordinary root CTA and provenance.
Native runtime, CSS, BSP, source art, actors and legacy links remain exact.
"""
import argparse,json,shutil
from pathlib import Path
from stage_tithe_r7_candidate import sha,inventory,read,write
CANDIDATE='b7e1ac7ba01c92211e0f975e089e71a07be3c5d0717555e21012a96ef7a005da'
OLD_LINK='&amp;galleryArt=1&amp;cinematic=1">Начать смену VII'
NEW_LINK='&amp;galleryArt=1&amp;cinematic=1&amp;tithe=1">Начать смену VII'
OLD_COPY='Познакомьтесь с жителями, разберитесь в документах и решите, кому доверять.'
NEW_COPY=OLD_COPY+' После завершения вернитесь к стартовому экрану, чтобы открыть Десятину.'
NOTICE='\n## R7.1: Десятина\nОдиннадцать нативных моделей весовой и реестра: оригинальная авторская процедурная геометрия, текстуры, надписи и состояния, созданные для Atelier. Использование без покупки сторонних ассетов. Надписи — растровые изображения, отрисованные libre-шрифтами DejaVu Sans и DejaVu Sans Mono; приложены условия DejaVu/Bitstream Vera. Источник: `mmo/xash/art-pipeline/tithe-r7`. Новая музыка и звуки не добавлены.\n'
def main():
 p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);p.add_argument('--font-license',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();assert not a.out.exists();assert sha(a.candidate/'hive-build-manifest.json')==CANDIDATE;m=read(a.candidate/'hive-build-manifest.json');n=read(a.candidate/'shift-lab-manifest.json');assert m['files']==inventory(a.candidate,{'hive-build-manifest.json'});assert len(m['files'])==441
 receipts=read(a.proof);assert receipts['status']=='pass' and receipts['candidateManifestSha256']==CANDIDATE and {r['choice'] for r in receipts['proof']}=={'report','redistribute','negotiated'} and sum(r['actions'] for r in receipts['proof'])==27
 shutil.copytree(a.candidate,a.out);idx=a.out/'index.html';old=idx.read_text();assert old.count(OLD_LINK)==old.count(OLD_COPY)==1;new=old.replace(OLD_LINK,NEW_LINK).replace(OLD_COPY,NEW_COPY);idx.write_text(new)
 notice=a.out/'licenses/THIRD_PARTY.md';notice.write_text(notice.read_text()+NOTICE);shutil.copy2(a.font_license,a.out/'licenses/DEJAVU-LICENSE.txt')
 meta={'candidateManifestSha256':CANDIDATE,'nativeBranchQa':'all-three-pass','rootAccessQa':'pending','receiptSha256':sha(a.proof)};n['kind']='private-r7-tithe-checked-native-branch-candidate';n['r7IsolatedCandidate']=meta;n['changedFiles']['index.html']=sha(idx);n['changedFiles']['licenses/THIRD_PARTY.md']=sha(notice);n['changedFiles']['licenses/DEJAVU-LICENSE.txt']=sha(a.out/'licenses/DEJAVU-LICENSE.txt');n['files']=inventory(a.out,{'hive-build-manifest.json','shift-lab-manifest.json'});write(a.out/'shift-lab-manifest.json',n)
 m['r7IsolatedCandidate']=meta;m['files']=inventory(a.out,{'hive-build-manifest.json'});m['fileCount']=len(m['files']);m['totalBytes']=sum(x['bytes'] for x in m['files']);write(a.out/'hive-build-manifest.json',m)
 base={x['path']:x['sha256'] for x in inventory(a.candidate,set())};actual={x['path']:x['sha256'] for x in inventory(a.out,set())};changed=[k for k in base if base[k]!=actual.get(k)];added=set(actual)-set(base);assert set(changed)=={'hive-build-manifest.json','shift-lab-manifest.json','index.html','licenses/THIRD_PARTY.md'};assert added=={'licenses/DEJAVU-LICENSE.txt'};assert len(actual)==443
 print(json.dumps({'status':'root-access-candidate-static-pass','rootAccessQa':'pending','fileCount':len(actual),'changed':changed,'added':sorted(added),'manifestSha256':sha(a.out/'hive-build-manifest.json'),'indexSha256':sha(idx),'candidateManifestSha256':CANDIDATE},indent=2))
if __name__=='__main__':main()

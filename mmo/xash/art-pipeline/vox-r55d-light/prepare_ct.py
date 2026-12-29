# Reproducible scratch input authoring only; new directory required, never overwrite original.
if not __debug__: raise RuntimeError('Run exact R55d verifier without Python -O')
import pathlib,struct,re,hashlib,json,sys
P=pathlib.Path;src=P(sys.argv[1]);out=P(sys.argv[2]);assert not out.exists();out.mkdir();r=src.read_bytes();H=lambda d:hashlib.sha256(d).hexdigest();assert H(r)=='d5a5b3a53df83983b08ec2d986f6c7d958782dd1a2669bddd00e85bda90e7cc4';o,n=struct.unpack_from('<ii',r,4);old=r[o:o+n].rstrip(b'\0').decode('ascii');groups=re.findall(r'\{[^}]*\}\n',old);assert len(groups)==20 and ''.join(groups)==old;records=[]
for arm in ['C1','C2','T1','T2']:
 g=groups.copy()
 for i in range(2,18):assert '"classname" "light"'in g[i];g[i]=g[i][:-2]+'"_nostaticlight" "1"\n}\n'
 assert '"origin" "-432 211 113"'in g[18]and '"origin" "0 643 218"'in g[19]and '"_light" "199 226 191 240"'in g[18]and '"_light" "199 226 191 240"'in g[19]
 if arm[0]=='T':g[18]=g[18].replace('"_light" "199 226 191 240"','"_light" "199 150 90 240"');g[19]=g[19].replace('"_light" "199 226 191 240"','"_light" "80 226 191 240"')
 ent=(''.join(g)+'\0').encode();z=bytearray(r);assert len(z)%4==0;struct.pack_into('<ii',z,4,len(z),len(ent));z.extend(ent);assert z[12:len(r)]==r[12:]and z[:4]==r[:4];d=out/f'light-diff-{arm}';d.mkdir();(d/'hive_vox.bsp').write_bytes(z);(d/'input-entities.txt').write_bytes(ent);records.append({'arm':arm,'inputBSP':H(z),'scratchEntitySHA':H(ent),'entityBytes':len(ent),'originalSHA':H(r)})
assert all(x['inputBSP']==('e596b46cfec0062d5a2bd8eda401b5c39c7a8e39aa84e42bb38178653ff3c79a' if x['arm'][0]=='C' else '33cbe712844764696c7c988c9325b489ee4afca248ddf54447ec993dabd7d14e') for x in records);assert src.read_bytes()==r
(out/'light-diff-inputs.json').write_text(json.dumps(records,indent=2))

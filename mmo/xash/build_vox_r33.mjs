// Deterministic export of original Blender-authored R33 native machine kit.
import {mkdtemp,mkdir,copyFile,rm,readFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const out=resolve(process.env.VOX_R33_OUT||'mmo/xash/.build/chapters/vox/r33-machine');
const tmp=await mkdtemp(join(tmpdir(),'vox-r33-'));
try{
 execFileSync('python3',[fileURLToPath(new URL('./art-pipeline/vox-r33/source/export_native.py',import.meta.url)),tmp],{stdio:'inherit'});
 const raw=await readFile(join(tmp,'manifest.json'));if(createHash('sha256').update(raw).digest('hex')!=='a2e40615f7a11c55bd8397c7c898e47673c43fb5659b38971bc3f31e0521602c')throw Error('R33 export differs from accepted native manifest');
 const manifest=JSON.parse(raw);await mkdir(out,{recursive:true});
 for(const e of manifest.models){if(!/^vox_r33_(stack_l|stack_r|arch|wall|wall_upper|relay|rear)\.mdl$/.test(e.file))throw Error('Unexpected Vox model');const bytes=await readFile(join(tmp,e.file));if(bytes.length!==e.bytes||createHash('sha256').update(bytes).digest('hex')!==e.sha256)throw Error('Vox model hash mismatch');await copyFile(join(tmp,e.file),join(out,e.file));}
 await copyFile(join(tmp,'manifest.json'),join(out,'manifest.json'));
}finally{await rm(tmp,{recursive:true,force:true})}

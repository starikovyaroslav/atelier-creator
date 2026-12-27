// R30: deterministic original Blender-evaluated native worm build. The previous
// R2 implementation remains in Git history; build_solo_site.py contract unchanged.
import {mkdtemp, mkdir, copyFile, rm} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
const out=resolve(process.env.ARRAKIS_WORM_OUT||'mmo/xash/.build/arrakis/worm');
const tmp=await mkdtemp(join(tmpdir(),'arrakis-worm-r30-'));
try {
 execFileSync('python3',[fileURLToPath(new URL('./art-pipeline/arrakis-r30/source/export_native.py',import.meta.url)),tmp],{stdio:'inherit'});
 await mkdir(out,{recursive:true});
 for(const name of ['arrakis_worm_body.mdl','arrakis_worm_head.mdl','manifest.json'])await copyFile(join(tmp,name),join(out,name));
} finally { await rm(tmp,{recursive:true,force:true}); }

// Build a static deploy with only original project assets and JS, never game binaries.
import {cp,mkdir,rm,writeFile,copyFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
const root=fileURLToPath(new URL('../',import.meta.url));
const out=join(root,'dist-hosted');
execFileSync(process.execPath,[join(root,'tools/wasm-prepare.mjs'),'--hosted'],{stdio:'inherit'});
await rm(out,{recursive:true,force:true});
await mkdir(join(out,'wasm-lab/runtime'),{recursive:true});
for(const name of ['index.html','src'])await cp(join(root,name),join(out,name),{recursive:true});
for(const name of ['index.html','game'])await cp(join(root,'wasm-lab',name),join(out,'wasm-lab',name),{recursive:true});
for(const name of ['lab.js','model-export.js'])await copyFile(join(root,'wasm-lab/runtime',name),join(out,'wasm-lab/runtime',name));
await copyFile(join(root,'wasm-lab/README.md'),join(out,'wasm-lab/README.md'));
await writeFile(join(out,'.nojekyll'),'');
console.log('Hosted port prepared in dist-hosted; external, pinned game data is fetched by the visitor.');

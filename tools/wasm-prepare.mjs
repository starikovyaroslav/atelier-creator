// Pin the exact tested upstream build; do not commit/distribute its binaries or game assets.
import {createHash} from 'node:crypto';
import {readFile,writeFile,mkdir,rename,rm} from 'node:fs/promises';
import {dirname,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
import {build} from 'esbuild';
const root=fileURLToPath(new URL('../',import.meta.url));
const runtime=join(root,'wasm-lab/runtime');
const commit='c8ad29e278d18572d24f56aebd51259423180962';
const base='https://raw.githubusercontent.com/x8BitRain/webXash/'+commit+'/';
const paths=[
 ['xash3d-fwgs/dist/xash.wasm','xash.wasm','a633544237384cb527045958677bc270477e51c4455691203259c97e1aa3633a'],
 ['xash3d-fwgs/dist/filesystem_stdio.wasm','filesystem_stdio.wasm','225b85aee994314e593b880a45ef698d93cf6f7e49d1d186658eb3762dc0a882'],
 ['xash3d-fwgs/dist/libref_webgl2.wasm','libref_webgl2.wasm','b7cdbb44250654e750c4694d8b980270885948f41bc47243825c9b28328efa53'],
 ['xash3d-fwgs/dist/libmenu.wasm','libmenu.wasm','a7bf259b62f10ad094482cebea996e2c2eb76fba5ba58964afd4fafb6d6f9242'],
 ['xash3d-fwgs/dist/valve/extras.pk3','extras.pk3','2460323748d68a51f0888f1fe37262063e86f5910ae9d75180b57c071b605089'],
 ['hlsdk-portable/dist/valve/dlls/hl_emscripten_wasm32.wasm','hl_emscripten_wasm32.wasm','c91698bee211504ac43d74a95ecf7a8226ea99790ba5b55deb9c129a4154668d'],
 ['hlsdk-portable/dist/valve/cl_dlls/client_emscripten_wasm32.wasm','client_emscripten_wasm32.wasm','98a8f823520be4f481bacd36422adf8efbed736792308e47e2e528053327f89a'],
 ['xash3d-fwgs/dist/xash3d.js','upstream/xash3d.js','c767dda8cc708bfa15bb771455655138c22bf36d7c4030882ea5b49475b85b6f'],
 ['xash3d-fwgs/dist/constants.js','upstream/constants.js','1b9f0fa372b2c3bb4a79d555b699e2a75d17763c9a5c0b72008c96bbc5a2ee40'],
 ['xash3d-fwgs/dist/generated/xash.js','upstream/generated/xash.original.js','b7def419a2ad5ab25cc6765619d989540eff5fe108da5a92acbac0fb96c819c0'],
];
const demo=['hl/uplink.zip','demo.zip','3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088'];
const hosted=process.argv.includes('--hosted');
if(process.argv.includes('--demo')) paths.push(demo);
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
for(const [remote,local,expected] of paths){
 const file=join(runtime,local);await mkdir(dirname(file),{recursive:true});
 try{if(sha(await readFile(file))===expected){console.log('verified',local);continue;}}catch{/* download */}
 const tmp=file+'.download';
 try{
  execFileSync('curl',['-fL','--retry','2','--max-time','120',base+remote,'-o',tmp],{stdio:'inherit'});
  if(sha(await readFile(tmp))!==expected)throw new Error('SHA-256 mismatch: '+local);
  await rename(tmp,file);console.log('verified',local);
 }finally{await rm(tmp,{force:true});}
}
// The upstream current generated JS exposes a CommonJS default, while its wrapper uses ESM.
// Apply one explicit local compatibility correction (leave the verified bytes untouched).
const raw=await readFile(join(runtime,'upstream/generated/xash.original.js'),'utf8');
if(!raw.includes('module.exports.default = Module'))throw new Error('Unexpected upstream glue');
const startMarker='start: () => {';
if(raw.split(startMarker).length!==2)throw new Error('Unexpected upstream command bridge layout');
// Emscripten's ccall exists internally but is not exported on this build.
// Provide a narrow bridge used only for the generated local map names.
const glue=raw.replace(startMarker,"command: (cmd) => ccall('Cmd_ExecuteString', null, ['string'], [cmd]),\n            "+startMarker);
await writeFile(join(runtime,'upstream/generated/xash.js'),glue+'\nexport default Module;\n');
const hostedAssets=hosted?Object.fromEntries([...paths.filter(([,local])=>!local.startsWith('upstream/')),demo].map(([remote,local,hash])=>[local,{url:base+remote,hash}])):null;
await build({entryPoints:[join(root,'wasm-lab/loader.mjs')],define:{__ATELIER_HOSTED_ASSETS__:JSON.stringify(hostedAssets)},bundle:true,format:'esm',platform:'browser',outfile:join(runtime,'lab.js'),logLevel:'error'});
await build({entryPoints:[join(root,'src/goldsrc/mdl.mjs')],bundle:true,format:'esm',platform:'browser',outfile:join(runtime,'model-export.js'),logLevel:'error'});
console.log('WASM Lab ready: npm start → http://127.0.0.1:8765/wasm-lab/');

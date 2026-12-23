// Bundle local browser sources against the already prepared, pinned runtime.
// Deliberately never downloads or overwrites native WASM candidates.
import {join} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {build} from 'esbuild';
const root=fileURLToPath(new URL('./',import.meta.url));
const runtime=join(root,'view/runtime');
export async function bundleRuntime(){
 await build({entryPoints:[join(root,'view/loader.mjs')],bundle:true,format:'esm',platform:'browser',outfile:join(runtime,'hive.js'),logLevel:'error'});
 await build({entryPoints:[join(root,'../../src/goldsrc/mdl.mjs')],bundle:true,format:'esm',platform:'browser',outfile:join(runtime,'model-export.js'),logLevel:'error'});
}
if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url)await bundleRuntime();

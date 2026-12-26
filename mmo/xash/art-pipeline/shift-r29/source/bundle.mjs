import {build} from './base/node_modules/esbuild/lib/main.js';
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
for(const dir of ['base','work']){
 const root='mmo/xash/view/';
 const result=await build({absWorkingDir:process.cwd()+'/'+dir,entryPoints:[root+'loader.mjs'],bundle:true,format:'esm',platform:'browser',outfile:root+'runtime/hive.js',write:false,logLevel:'error',nodePaths:[process.cwd()+'/base/node_modules']});
 const js=result.outputFiles[0].text.replace(/^\/\/ (?:[^\n]*\/)?node_modules\/fflate\/esm\/browser.js$/m, '// ../../../hive-resume/rebuild-deps/node_modules/fflate/esm/browser.js');
 if(dir==='base'){
  const old=readFileSync(dir+'/'+root+'runtime/hive.js','utf8');
  console.log('base byte identical',old===js);
  if(old!==js){writeFileSync('base-test.js',js);throw Error('Baseline build mismatch')}
 }else writeFileSync('output/hive.js',js);
}

// Current fresh expedition acceptance delegates to the V2 native workbench
// and branch route test. Legacy V1 compatibility has its own upgrade check.
import {fileURLToPath} from 'node:url';
if(!process.env.ARRAKIS_BRANCH)process.env.ARRAKIS_BRANCH=process.env.ARRAKIS_SKIP==='1'?'direct':'shade';
if(!process.env.ARRAKIS_OBJECT_MANIFEST)process.env.ARRAKIS_OBJECT_MANIFEST=fileURLToPath(new URL('./art-pipeline/arrakis-r4/objects/manifest.json',import.meta.url));
await import('./check_arrakis_r4_browser.mjs');

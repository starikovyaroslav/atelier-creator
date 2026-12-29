// Actual source module, no native renderer. Usage: node test_material_pin.mjs original-material-module ORIGINAL_BSP CANDIDATE_BSP
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {planR42AtriumMaterials as candidate} from '../../view/material-plan-r42.mjs';
const {planR42AtriumMaterials: original}=await import(pathToFileURL(resolve(process.argv[2])));
const a=new Uint8Array(await readFile(process.argv[3])),b=new Uint8Array(await readFile(process.argv[4]));
const base=['AT_STONE','AT_STEEL','AT_PAINT','AT_BRASS','AT_FLOOR','AT_RAIL','AT_GLASS','AT_FABRIC','AT_LIGHT','AT_COOL'];
const expected={names:['AT_STONE','AT_STEEL','AT_BRASS','AT_FLOOR','AT_RAIL','AT_COOL'],mode:'pinned-map-palette',reason:'exact'};
const call=(fn,bytes,eligible=true,names=base,map='hive_vox')=>fn(map,bytes,names,eligible);
assert.deepEqual(await call(original,a),expected);assert.deepEqual(await call(candidate,b),expected);
assert.equal((await call(original,b)).reason,'sha');assert.equal((await call(candidate,a)).reason,'sha');
assert.equal((await call(candidate,b,false)).reason,'route');assert.equal((await call(candidate,b,true,base.slice(1))).reason,'list');
assert.equal((await call(candidate,b,true,base,'unknown')).reason,'map');assert.equal((await call(candidate,b.slice(0,100))).reason,'format');
const changed=b.slice();changed[97348]^=1;assert.equal((await call(candidate,changed)).reason,'sha');
console.log(JSON.stringify({pass:9,scope:'actual ES module exact palette and guard behavior; native art already separately tested',expected},null,2));

import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {validatePermitModel} from './view/arrival-permit.mjs';
const dir=new URL('./.build/arrival-permit/',import.meta.url),m=JSON.parse(readFileSync(new URL('manifest.json',dir))),bytes=readFileSync(new URL(m.file,dir));
test('original non-combat permit viewmodel has bounded forward-facing native geometry',()=>{
 assert(validatePermitModel(m,bytes));assert.equal(createHash('sha256').update(bytes).digest('hex'),m.sha256);
 assert(m.bounds[0][0]>0&&m.bounds[1][0]<30&&m.bounds[1][2]<1);
 assert(m.triangles<=1800);assert(!validatePermitModel({...m,file:'../permit.mdl'},bytes));
 const bad=Buffer.from(bytes);bad[4]=0;assert(!validatePermitModel(m,bad));
});

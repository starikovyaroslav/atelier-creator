import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {validateHeroEntry} from './view/atrium-hero.mjs';
const dir=process.env.HIVE_HERO_OUT||'mmo/xash/.build/atrium-hero';
const hash=b=>createHash('sha256').update(b).digest('hex');
test('native hero artifacts have verified identity, MDL header and bounded collision footprint',async()=>{
 const manifest=JSON.parse(await readFile(join(dir,'manifest.json'),'utf8'));
 assert.equal(manifest.version,1);assert.equal(manifest.entries.length,2);
 for(const e of manifest.entries){
  assert(validateHeroEntry(e),e.id);const bytes=await readFile(join(dir,e.file));
  assert.equal(bytes.subarray(0,4).toString(),'IDST');assert.equal(bytes.readInt32LE(4),10);
  assert.equal(bytes.readInt32LE(72),bytes.length);assert.equal(bytes.length,e.bytes);assert.equal(hash(bytes),e.sha256);
  assert.deepEqual(e.bounds,[88,100].map(o=>[bytes.readFloatLE(o),bytes.readFloatLE(o+4),bytes.readFloatLE(o+8)]));
 }
 const archive=manifest.entries.find(e=>e.id==='atrium_archive_console');
 assert.equal(validateHeroEntry({...archive,anchor:[0,0,0]}),false);
 assert.equal(validateHeroEntry({...archive,bounds:[[-999,-999,0],[999,999,50]]}),false);
});

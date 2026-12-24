import assert from 'node:assert/strict';
import {test} from 'node:test';
import {standaloneConfig,standaloneDelta} from './view/standalone-bootstrap.mjs';

test('original bootstrap is deterministic and contains no borrowed assets',()=>{
 const a=standaloneConfig(),b=standaloneConfig();
 assert.deepEqual(a,b);
 assert(Object.keys(a).every(p=>p.startsWith('valve/')&&!p.includes('..')));
 assert(Object.keys(a).every(p=>!(/\.mdl|\.wav|\.mp3|\.ogg|\.pak|\.zip|\.bsp/i.test(p))));
 assert.equal(new TextDecoder().decode(a['valve/hive_bootstrap.tag']),'HIVE_ORIGINAL_BOOTSTRAP_V1\n');
});
test('local delta schema uses supported primitive field declarations',()=>{
 const source=standaloneDelta();
 const blocks=[...source.matchAll(/(\w+) none\n\{\n([^}]+)\n\}/g)];
 assert.deepEqual(blocks.map(x=>x[1]),['usercmd_t','entity_state_t','entity_state_player_t','custom_entity_state_t','clientdata_t','event_t','weapon_data_t']);
 for(const [,table,body] of blocks){
  const parsed=[...body.matchAll(/DEFINE_DELTA\( ([-\w.\[\]]+), ([A-Z_ |]+), (\d+), (\d+) \)/g)];
  assert.equal(parsed.length,body.split('\n').length,table);
  assert.equal(new Set(parsed.map(x=>x[1])).size,parsed.length,table);
  assert(parsed.every(x=>+x[3]>=1&&+x[3]<=32&&+x[4]>=1));
 }
});

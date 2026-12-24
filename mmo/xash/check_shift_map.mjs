import {test} from 'node:test';import assert from 'node:assert/strict';import {shiftAreaAt,shiftMapProjection} from './view/shift-map.mjs';
test('schematic follows visited and accepted sources, never reveals gated or unexplored rooms',()=>{
 const s={used:{accept:true}};const p=shiftMapProjection(s,['public-gallery'],{x:-15,y:0,z:9});
 assert.equal(p.current,'public-gallery');assert(p.zones.some(z=>z.id==='plaza'));assert(!p.zones.some(z=>z.id==='ration'||z.id==='service-gallery'||z.id==='public-archive'));
 const upper=shiftMapProjection(s,['public-gallery'],{x:-12,y:3,z:-1});assert.equal(upper.current,'public-archive');assert.equal(upper.position.y,3);
 assert.equal(shiftAreaAt({x:0,y:0,z:24}),'entry');
});

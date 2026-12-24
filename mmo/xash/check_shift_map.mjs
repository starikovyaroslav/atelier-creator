import {test} from 'node:test';import assert from 'node:assert/strict';import {shiftAreaAt,shiftMapBounds,shiftMapProjection} from './view/shift-map.mjs';
test('schematic follows visited and accepted sources, never reveals gated or unexplored rooms',()=>{
 const s={used:{accept:true}};const p=shiftMapProjection(s,['public-gallery'],{x:-15,y:0,z:9});
 assert.equal(p.current,'public-gallery');assert(p.zones.some(z=>z.id==='plaza'));assert(!p.zones.some(z=>z.id==='ration'||z.id==='service-gallery'||z.id==='public-archive'));
 const upper=shiftMapProjection(s,['public-gallery'],{x:-12,y:3,z:-1});assert.equal(upper.current,'public-archive');assert.equal(upper.position.y,3);
 assert.equal(shiftAreaAt({x:0,y:0,z:24}),'entry');
});

test('known-only viewbox gets larger with explored rooms but never implies hidden extent',()=>{
 const entry=shiftMapProjection({used:{}},[],{x:0,y:0,z:24});
 assert.deepEqual(shiftMapBounds(entry),[-8.3,13.5,16.6,15]);
 const publicArea=shiftMapProjection({used:{accept:true,'read-rule':true}},[],{x:-15,y:0,z:9});
 const box=shiftMapBounds(publicArea);
 assert(box[0]<-17.8&&box[0]+box[2]<9);
 assert(box[1]>-10&&box[1]+box[3]>27);
 assert(publicArea.zones.every(z=>z.id!=='service-gallery'&&z.id!=='ration'));
});

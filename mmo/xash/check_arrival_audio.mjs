import test from 'node:test';
import assert from 'node:assert/strict';
import {ARRIVAL_SOUND_SOURCES,arrivalSpatial} from './view/campaign-audio.mjs';
test('archive and exhaust are spatial, attenuated by deck and distance',()=>{
 const source=ARRIVAL_SOUND_SOURCES.find(s=>s.id==='archive'),p={x:source.x,y:source.y,z:source.z,yaw:0};
 assert.equal(arrivalSpatial(source,p).gain,source.level);
 assert(arrivalSpatial(source,{...p,y:0}).gain<source.level/10);
 assert(arrivalSpatial(source,{...p,x:p.x-12}).gain<source.level/10);
 assert(ARRIVAL_SOUND_SOURCES.some(s=>s.type==='vent'&&s.y===7.5));
 const left=arrivalSpatial(source,{...p,x:p.x+2}),right=arrivalSpatial(source,{...p,x:p.x-2});
 assert.equal(left.pan,-right.pan);assert.equal(left.gain,right.gain);
 assert.equal(arrivalSpatial(source,{...p,x:p.x+2,yaw:Math.PI}).pan,-left.pan);
});

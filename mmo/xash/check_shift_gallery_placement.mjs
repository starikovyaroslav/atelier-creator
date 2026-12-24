import {test} from 'node:test';import assert from 'node:assert/strict';
import {GALLERY_PLACEMENTS} from './view/shift-gallery-runtime.mjs';
import {RECONSTRUCTION_READY_PROP_PLACEMENTS} from './view/shift-ready-props.mjs';
import {SHIFT_LORE_PLACEMENTS} from './view/shift-lore-runtime.mjs';
import {SHIFT_INDUSTRIAL_PLACEMENTS} from './view/shift-industrial-runtime.mjs';
test('gallery props fit remaining 48 native static slots without overriding original art',()=>{
 // industrial mode suppresses last three original cargo placements.
 const reserved=[...RECONSTRUCTION_READY_PROP_PLACEMENTS.map((_,i)=>8+i),...SHIFT_LORE_PLACEMENTS.slice(0,11).map((_,i)=>24+i),...SHIFT_INDUSTRIAL_PLACEMENTS.map((_,i)=>38+i)];
 const added=GALLERY_PLACEMENTS.map(p=>p[0]);assert.equal(new Set(added).size,added.length);assert(added.every(n=>Number.isInteger(n)&&n>=8&&n<48&&!reserved.includes(n)));assert.equal(added.length,6);
 for(const [slot,id,x,y,z,yaw] of GALLERY_PLACEMENTS){assert(Number.isFinite(x+y+z+yaw));assert(Math.abs(x)>6&&Math.abs(x)<18&&Math.abs(z)<27);assert(y>=0&&y<6);assert(['ph_toolchest','ph_commode','ph_sconce','ph_pipe'].includes(id));}
});

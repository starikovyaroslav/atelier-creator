// Bounded decoded assets from an already SHA-verified ZIP. The original
// per-file inventory remains the authority; byte-identical TGA is mounted.
import {unzipSync} from 'fflate';
export const SHIFT_MATERIALS=Object.freeze(['AT_STONE','AT_STEEL','AT_PAINT','AT_BRASS','AT_FLOOR','AT_RAIL','AT_GLASS','AT_FABRIC','AT_LIGHT','AT_COOL','AT_RIB','AT_ARCHIVE','AT_SERVICE','AT_MARK','AT_GRATE','AT_IRON']);
export const shiftTextures=Object.freeze(SHIFT_MATERIALS.flatMap(n=>(n==='AT_LIGHT'||n==='AT_COOL'?['','_normal','_luma']:['','_normal']).map(s=>n+s+'.tga')));
const ROOT='/xash/shift/materials/';
export async function loadShiftMaterialPack(gate,bytes){
 if(!gate)throw Error('Verified material inventory required');
 const expected=new Map(shiftTextures.map(file=>[file,gate.record(ROOT+file)])),seen=new Set();
 const data=await bytes(ROOT+'textures.zip');
 if(data.byteLength>16*1024*1024)throw Error('Oversized material pack');
 let total=0;
 const files=unzipSync(data,{filter(info){
   const r=expected.get(info.name);
   if(!r||seen.has(info.name)||r.bytes!==info.originalSize||r.bytes>4*1024*1024||![0,8].includes(info.compression))throw Error('Unexpected texture archive entry: '+info.name);
   total+=r.bytes;if(total>32*1024*1024)throw Error('Texture archive expanded beyond budget');
   seen.add(info.name);return true;
 }});
 if(seen.size!==expected.size||Object.keys(files).length!==expected.size)throw Error('Incomplete material pack');
 await Promise.all([...expected].map(async([file])=>gate.verify(ROOT+file,files[file])));
 return files;
}

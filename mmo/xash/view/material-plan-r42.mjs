// R42: only exact known native map palettes can omit never-named map material bases.
// Unknown or malformed map, other route/quality/debug, or unexpected configured list
// retains original input material names. No path, texture, shader or asset mutation.
const R42_ATRIUM_BASES=Object.freeze(['AT_STONE','AT_STEEL','AT_PAINT','AT_BRASS','AT_FLOOR','AT_RAIL','AT_GLASS','AT_FABRIC','AT_LIGHT','AT_COOL']);
const R42_ATRIUM_MAPS=Object.freeze({"hive_atrium_vii":{"sha256":"e2a8ff46e30f6b3dd48094a739b5486c77c95e5ffbb2b3b82043c542d16e106f","palette":["AT_BRASS","AT_COOL","AT_FLOOR","AT_LIGHT","AT_PAINT","AT_RAIL","AT_STEEL","AT_STONE"]},"hive_epilogue":{"sha256":"e12ec03569d11525c42d7ecb7703dae2d9822810cb68b37170c67a0c82e74294","palette":["AT_BRASS","AT_COOL","AT_FLOOR","AT_LIGHT","AT_RAIL","AT_STEEL","AT_STONE"]},"hive_vox":{"sha256":"3ba5331074ac0a23253f3974780af5dc6ed8f12f50d9e77355145651d04a6e3c","palette":["AT_BRASS","AT_COOL","AT_FLOOR","AT_RAIL","AT_STEEL","AT_STONE"]},"hive_verdict":{"sha256":"f0ec0c147ec634c6695890017254921007eb71d129897dfd21b175321740ab12","palette":["AT_BRASS","AT_COOL","AT_FLOOR","AT_LIGHT","AT_STEEL","AT_STONE"]},"hive_tithe":{"sha256":"e139ff7ec0e96c5cd385b2eeadf7fb2112db157a03bfc4dbaff36bed2ca7f6ca","palette":["AT_BRASS","AT_COOL","AT_LIGHT","AT_PAINT","AT_RAIL","TT2_CAST","TT2_INSPECT","TT2_OXIDE","TT2_PANEL","TT2_PIPE","TT2_RECESS","TT2_STONE","TT2_VENT","TT3_CAST","TT3_DARK","TT3_HAZARD","TT3_MOTOR","TT3_OXIDE","TT_A17","TT_B04","TT_BRONZE","TT_CIVIC","TT_COLUMN","TT_FLOOR","TT_GRATE","TT_LEDGER","TT_LIFT","TT_METAL","TT_OBSERVE","TT_ROOF","TT_WALL"]}});
export async function planR42AtriumMaterials(mapName,mapBytes,baseNames,eligible){
 const full=reason=>({names:baseNames,mode:'full-list',reason});
 if(!eligible)return full('route');
 if(!Array.isArray(baseNames)||baseNames.length!==R42_ATRIUM_BASES.length||baseNames.some((x,i)=>x!==R42_ATRIUM_BASES[i]))return full('list');
 if(!Object.hasOwn(R42_ATRIUM_MAPS,mapName)||!(mapBytes instanceof Uint8Array))return full('map');
 const pin=R42_ATRIUM_MAPS[mapName];
 try{
  const v=new DataView(mapBytes.buffer,mapBytes.byteOffset,mapBytes.byteLength);
  if(mapBytes.byteLength<124||v.getInt32(0,true)!==30)return full('format');
  const o=v.getInt32(20,true),size=v.getInt32(24,true);
  if(o<124||size<4||o+size>mapBytes.byteLength)return full('bounds');
  const n=v.getInt32(o,true);if(n<1||n>4096||4+4*n>size)return full('count');
  const names=new Set();
  for(let i=0;i<n;i++){
   const off=v.getInt32(o+4+4*i,true);
   if(off<4+4*n||off+40>size)return full('entry');
   const raw=mapBytes.subarray(o+off,o+off+16),end=raw.indexOf(0);
   const name=String.fromCharCode(...(end<0?raw:raw.subarray(0,end)));
   if(!/^[A-Z0-9_]+$/.test(name)||names.has(name))return full('name');
   names.add(name);
  }
  if(JSON.stringify([...names].sort())!==JSON.stringify(pin.palette))return full('palette');
  const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',mapBytes)),x=>x.toString(16).padStart(2,'0')).join('');
  if(sha!==pin.sha256)return full('sha');
  return {names:baseNames.filter(x=>names.has(x)),mode:'pinned-map-palette',reason:'exact'};
 }catch{return full('format');}
}

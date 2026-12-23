// Small original world-state props, encoded to the native Studio format.
// No DOM substitute for seeing gates and changing powered devices inside Xash.
function boxMesh(name,min,max,texture){
 const [x,y,z]=min,[X,Y,Z]=max;
 const faces=[
 [[[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]],[0,0,-1]],
 [[[x,y,Z],[x,Y,Z],[X,Y,Z],[X,y,Z]],[0,0,1]],
 [[[x,y,z],[x,y,Z],[X,y,Z],[X,y,z]],[0,-1,0]],
 [[[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],[0,1,0]],
 [[[x,y,z],[x,Y,z],[x,Y,Z],[x,y,Z]],[-1,0,0]],
 [[[X,y,z],[X,y,Z],[X,Y,Z],[X,Y,z]],[1,0,0]]
 ];
 const pos=[],normal=[],uv=[],idx=[];
 for(const [verts,n] of faces){const i=pos.length/3;for(let j=0;j<4;j++){pos.push(...verts[j]);normal.push(...n);uv.push(...[[0,0],[1,0],[1,1],[0,1]][j]);}idx.push(i,i+1,i+2,i,i+2,i+3);}
 return {name,position:new Float32Array(pos),normal:new Float32Array(normal),uv:new Float32Array(uv),indices:new Uint32Array(idx),texture};
}
function tex(rgb,fullbright=false,stripe=false){
 const rgba=[];for(let i=0;i<64;i++){const col=stripe&&((i%8+Math.floor(i/8))%8)<4?[38,31,23]:rgb;rgba.push(...col,255);}
 return {width:8,height:8,rgba:new Uint8Array(rgba),fullbright,masked:false};
}
const metal=tex([75,63,48]),stripe=tex([209,161,54],false,true),off=tex([175,32,22],true),on=tex([69,220,168],true);
export async function encodeCampaignProps(encode){
 const boxes=(defs)=>defs.map(([name,min,max,texture])=>boxMesh(name,min,max,texture));
 const gate=boxes([['beam',[-172,-8,13],[172,8,46],1],['foot_l',[-176,-13,0],[-156,13,48],0],['foot_r',[156,-13,0],[176,13,48],0],['plate',[-22,-10,20],[22,10,43],2]]);
 const hazard=boxes([['foot',[-46,-8,0],[46,8,8],0],['post',[-5,-5,8],[5,5,45],0],['plate',[-43,-6,30],[43,6,54],1],['lamp',[-13,-7,36],[13,7,49],2]]);
 const light=(n)=>boxes([['base',[-12,-12,0],[12,12,8],0],['column',[-7,-7,8],[7,7,95],0],['lamp',[-12,-12,94],[12,12,108],n]]);
 const terminal=(n)=>boxes([['base',[-19,-13,0],[19,13,57],0],['screen',[-14,-15,37],[14,-12,55],n],['trim',[-22,-16,22],[22,16,28],1]]);
 const defs={rpg_gate:gate,rpg_hazard:hazard,rpg_light_off:light(2),rpg_light_on:light(3),rpg_terminal_off:terminal(2),rpg_terminal_on:terminal(3)};
 const out={};for(const [name,meshes] of Object.entries(defs)){const r=await encode({version:1,meshes,textures:[metal,stripe,off,on]},{animated:false,targetTriangles:1200});out[name]=r.bytes;}return out;
}

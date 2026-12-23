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
 const rgba=[];for(let y=0;y<32;y++)for(let x=0;x<32;x++){const z=(x*13+y*41+x*y*7)%19-9;let col=stripe&&((x+y)%16)<7?[31,28,23]:rgb;if(fullbright&&y%7===0)col=col.map(c=>Math.round(c*.45));rgba.push(...col.map(c=>Math.max(0,Math.min(255,c+z))),255);}
 return {width:32,height:32,rgba:new Uint8Array(rgba),fullbright,masked:false};
}
const metal=tex([58,64,61]),dark=tex([34,39,40]),brass=tex([118,82,46]),stripe=tex([209,161,54],false,true),off=tex([175,32,22],true),on=tex([69,220,168],true);
export async function encodeCampaignProps(encode){
 const boxes=(defs)=>defs.map(([name,min,max,texture])=>boxMesh(name,min,max,texture));
 const gate=boxes([['beam',[-172,-8,13],[172,8,46],1],['foot_l',[-176,-13,0],[-156,13,48],0],['foot_r',[156,-13,0],[176,13,48],0],['plate',[-22,-10,20],[22,10,43],2],['top',[-172,-9,45],[172,9,49],4]]);
 const hazard=boxes([['foot',[-46,-8,0],[46,8,8],0],['post',[-5,-5,8],[5,5,45],0],['plate',[-43,-6,30],[43,6,54],1],['lamp',[-13,-7,36],[13,7,49],2]]);
 const light=(n)=>boxes([['base',[-15,-15,0],[15,15,8],4],['column',[-6,-6,8],[6,6,93],0],['collar',[-10,-10,14],[10,10,23],5],['housing',[-14,-14,91],[14,14,106],4],['glass',[-12,-12,96],[12,12,104],n],['cap',[-17,-17,106],[17,17,110],5]]);
 const terminal=(n)=>boxes([['base',[-23,-15,0],[23,15,7],4],['casing',[-19,-13,7],[19,13,55],0],['screenframe',[-19,-16,35],[19,-12,56],4],['screen',[-14,-18,38],[14,-16,52],n],['keyboard',[-14,-23,24],[14,-13,32],4],['stripe',[-22,-16,8],[22,-14,15],1],['vents',[-22,11,18],[22,14,41],5],['hood',[-22,-16,56],[22,16,60],4]]);
 const supply=boxes([['base',[-20,-16,0],[20,16,5],4],['cabinet',[-18,-14,5],[18,14,57],0],['door1',[-17,-17,7],[-1,-14,55],4],['door2',[1,-17,7],[17,-14,55],4],['trim',[-20,-18,55],[20,-14,60],1],['handle',[-3,-19,26],[3,-16,36],5]]);
 const generator=(n)=>boxes([['base',[-48,-30,0],[48,30,8],4],['housing',[-42,-26,8],[42,26,47],0],['side',[-45,-28,8],[-36,28,51],5],['right',[36,-28,8],[45,28,51],5],['top',[-45,-28,47],[45,28,53],4],['vent1',[-25,-30,15],[-8,-26,40],4],['vent2',[8,-30,15],[25,-26,40],4],['gauge',[-8,-31,30],[8,-27,43],n],['stripe',[-44,-31,8],[44,-27,14],1],['pipeL',[-27,-10,50],[-16,10,72],5],['pipeR',[16,-10,50],[27,10,72],5]]);
 const cargo=(n)=>boxes([['crate',[-18,-18,0],[18,18,25],5],['plank1',[-20,-20,2],[20,20,5],0],['plank2',[-20,-20,21],[20,20,25],0],['seal',[-5,-20,10],[5,-18,20],n],['strap',[-3,-20,0],[3,20,26],4]]);
 const defs={rpg_cargo_pending:cargo(2),rpg_cargo_verified:cargo(3),rpg_gate:gate,rpg_hazard:hazard,rpg_light_off:light(2),rpg_light_on:light(3),rpg_terminal_off:terminal(2),rpg_terminal_on:terminal(3),rpg_supply:supply,rpg_generator_off:generator(2),rpg_generator_on:generator(3)};
 const out={};for(const [name,meshes] of Object.entries(defs)){const r=await encode({version:1,meshes,textures:[metal,stripe,off,on,dark,brass]},{animated:false,targetTriangles:1200});out[name]=r.bytes;}return out;
}

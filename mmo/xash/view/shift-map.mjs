import layout from './shift-vii-layout.json' with {type:'json'};
import {ACTIONS} from '../design/shift-vii-contract.mjs';
const byArea=Object.fromEntries(layout.interactions.map(a=>[a.id,a.area]));
const names={entry:'Вход',plaza:'Площадь', 'public-gallery':'Публичная галерея','service-gallery':'Служебная галерея','public-archive':'Архив · +3 м',ration:'Окно пайка'};
export function shiftAreaAt(pos){
 if(!pos||![pos.x,pos.y,pos.z].every(Number.isFinite))return null;
 return layout.zones.find(z=>Math.abs(z.level-pos.y)<.7&&pos.x>=z.x[0]&&pos.x<=z.x[1]&&pos.z>=z.z[0]&&pos.z<=z.z[1])?.id??null;
}
export function shiftMapProjection(state,visited=[],position=null){
 const known=new Set(['entry',...visited]);
 for(const action of ACTIONS)if(state.used?.[action.id]){
  const area=byArea[action.target];if(area)known.add(area);
 }
 const current=shiftAreaAt(position);if(current)known.add(current);
 const zones=layout.zones.filter(z=>known.has(z.id)).map(z=>({id:z.id,name:names[z.id],level:z.level,x:[...z.x],z:[...z.z]}));
 // No hidden rooms, NPC coordinates or undiscovered quest markers.
 return{zones,current,position:current?{x:position.x,z:position.z,y:position.y}:null,stairs:known.has('public-gallery')?{x:layout.stair.x,z:[layout.stair.zEnd,layout.stair.zStart]}:null};
}

// Fit only the already-known areas, with a legible border and no secret map extent.
export function shiftMapBounds({zones,stairs}){
 const x=zones.flatMap(z=>z.x),z=zones.flatMap(z=>z.z);
 if(stairs){x.push(...stairs.x);z.push(...stairs.z);}
 const pad=1.5;
 const left=Math.min(...x)-pad,top=Math.min(...z)-pad;
 return [left,top,Math.max(...x)+pad-left,Math.max(...z)+pad-top];
}

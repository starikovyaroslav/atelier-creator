import {ambientActor} from './arrival-ambient.mjs';
const routes={
 tithe:{'shift-worker':[[-7.5,-5],[-10.8,-5]],watchman:[[16,-17],[16,-13]]},
 vox:{tech:[[-12,-17],[-8,-17]]},
 verdict:{resident:[[14,5],[12,4.5]]},
 epilogue:{'resident-a':[[-14,6],[-11,6]],'resident-b':[[9,-5],[12,-5]]}
};
export function chapterActor(zone,id,base,seconds,options){
 const result=ambientActor(id,base,seconds,options),path=routes[zone]?.[id];if(!path||options.talking)return result;
 const [a,b]=path,length=Math.hypot(b[0]-a[0],b[1]-a[1]),speed=.92,travel=length/speed,period=2*(travel+2.2),t=seconds%period,forward=t<travel+2.2,leg=forward?t:t-travel-2.2,moving=leg<travel,f=Math.max(0,Math.min(1,leg/travel)),u=forward?f:1-f;
 return {...result,x:a[0]+(b[0]-a[0])*u,z:a[1]+(b[1]-a[1])*u,yaw:Math.atan2(-(b[1]-a[1])*(forward?1:-1),(b[0]-a[0])*(forward?1:-1))+Math.PI,sequence:moving?1:0,speed:moving?speed:0};
}

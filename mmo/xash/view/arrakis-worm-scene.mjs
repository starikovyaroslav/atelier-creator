import layout from './arrakis-layout.json' with {type:'json'};
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
function cat(a,b,c,d,t){return b.map((v,i)=>.5*((2*v)+(-a[i]+c[i])*t+(2*a[i]-5*v+4*c[i]-d[i])*t*t+(-a[i]+3*v-3*c[i]+d[i])*t*t*t));}
const path=layout.worm.path,table=[{at:0,p:path[0]}];let length=0;
for(let i=0;i<path.length-1;i++)for(let k=1;k<=40;k++){const p=cat(path[Math.max(0,i-1)],path[i],path[i+1],path[Math.min(path.length-1,i+2)],k/40),prev=table.at(-1).p;length+=Math.hypot(...p.map((v,j)=>v-prev[j]));table.push({at:length,p});}
function at(distance){if(distance<0||distance>length)return null;let lo=0,hi=table.length-1;while(hi-lo>1){const m=(hi+lo)>>1;if(table[m].at<=distance)lo=m;else hi=m;}const a=table[lo],b=table[hi],f=(distance-a.at)/Math.max(.001,b.at-a.at);return mix(a.p,b.p,f);}
export const WORM_COUNT=12,WORM_SPACING=4.25,WORM_HEAD_GAP=5.9,WORM_DURATION=layout.worm.durationMs;
export function wormSceneSample(ms){
 const time=Math.max(0,Math.min(1,ms/WORM_DURATION)), travel=Math.max(0,Math.min(1,(time-.06)/.94)),head=(length+WORM_HEAD_GAP+(WORM_COUNT-2)*WORM_SPACING)*travel,segments=[];
 for(let slot=0;slot<WORM_COUNT;slot++){
  const d=head-(slot===0?0:WORM_HEAD_GAP+(slot-1)*WORM_SPACING),p=at(d);if(!p||p[1]<-6.3)continue;
  const a=at(Math.max(0,d-.25)),b=at(Math.min(length,d+.25)),v=b.map((n,i)=>n-a[i]);
  const yaw=Math.atan2(-v[2],v[0])*180/Math.PI,pitch=-Math.atan2(v[1],Math.hypot(v[0],v[2]))*180/Math.PI;
  segments.push({slot,model:slot===0?'arrakis_worm_head':'arrakis_worm_body',x:p[0]*36,y:-p[2]*36,z:p[1]*36,yaw,pitch});
 }
 const caption=time<.17?'Песок на горизонте движется.':time<.58?'ШАЙ-ХУЛУД · Не сходите с камня.':time<.83?'Гигант уходит под дюны.':'Путь снова свободен.';
 const contacts=segments.filter(s=>s.z<4.2*36).map(s=>({x:s.x,y:s.y,z:Math.max(0,s.z),strength:Math.max(0,1-Math.abs(s.z/36-.3)/6.5)}));
 return{done:ms>=WORM_DURATION,caption,segments,contacts,time};
}

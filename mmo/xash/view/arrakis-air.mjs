// Original screen compositing pass for the distant, native-world dust plume.
// Contact coordinates come from the physical worm spline, never a fixed HUD
// or pre-rendered shot. Existing engine particles remain active underneath.
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function project(p,eye,view,w,h){
 const yaw=view[4]*Math.PI/180,pitch=-view[3]*Math.PI/180;
 const f=[Math.cos(pitch)*Math.cos(yaw),Math.cos(pitch)*Math.sin(yaw),Math.sin(pitch)];
 const right=[Math.sin(yaw),-Math.cos(yaw),0];const up=[-Math.sin(pitch)*Math.cos(yaw),-Math.sin(pitch)*Math.sin(yaw),Math.cos(pitch)];
 const d=p.map((v,i)=>v-eye[i]);const dot=a=>a.reduce((s,v,i)=>s+v*d[i],0),z=dot(f);if(z<180)return null;
 const lens=w/(2*Math.tan(74*Math.PI/360));return [w*.5+dot(right)*lens/z,h*.5-dot(up)*lens/z,lens/z];
}
const rand=(i)=>{const a=Math.sin(i*12.9898+37.719)*43758.5453;return a-Math.floor(a);};
export function arrakisAir(canvas,reduceMotion){
 if(reduceMotion)return {draw(){},close(){},get count(){return 0;}};
 const air=document.createElement('canvas');air.className='arrakis-air';air.setAttribute('aria-hidden','true');Object.assign(air.style,{position:'fixed',pointerEvents:'none',zIndex:'3',background:'transparent',mixBlendMode:'screen'});document.body.append(air);const ctx=air.getContext('2d',{alpha:true});let count=0;
 if(!ctx){air.remove();return {draw(){},close(){},get count(){return 0;}};}
 function draw(sample,eye,view){
  const r=canvas.getBoundingClientRect(),w=Math.max(1,Math.round(r.width)),h=Math.max(1,Math.round(r.height));if(air.width!==w||air.height!==h){air.width=w;air.height=h;}Object.assign(air.style,{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px'});ctx.clearRect(0,0,w,h);count=0;
  // Up to four local billows at the emerging/submerging contacts. The actual
  // near camera and HUD are excluded; no full-screen fog filter.
  for(const [j,c] of sample.contacts.slice(0,4).entries()){
   if(c.strength<.06)continue;
   for(let i=0;i<9;i++){
    const k=j*19+i,p=(sample.time*3.1+rand(k))%1;
    const x=c.x+(rand(k+13)-.5)*200+140*p,y=c.y+(rand(k+41)-.5)*130,z=Math.max(0,c.z)+25+160*p;
    const screen=project([x,y,z],eye,view,w,h);if(!screen)continue;
    const [sx,sy,scale]=screen,rad=clamp((50+75*p)*scale,3,w*.09);if(sx+rad<0||sx-rad>w||sy+rad<0||sy-rad>h)continue;
    const alpha=.10*c.strength*Math.sin(Math.PI*p);const g=ctx.createRadialGradient(sx,sy,0,sx,sy,rad);g.addColorStop(0,`rgba(207,155,91,${alpha})`);g.addColorStop(.4,`rgba(192,134,73,${alpha*.6})`);g.addColorStop(1,'rgba(173,112,62,0)');ctx.fillStyle=g;ctx.fillRect(sx-rad,sy-rad,2*rad,2*rad);count++;
   }
  }
 }
 return {draw,close(){air.remove();},get count(){return count;}};
}

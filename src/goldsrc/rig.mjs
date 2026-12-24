// The Atelier mesh is an authored A-pose without a rig. Derive a conservative
// single-bone GoldSrc skeleton from its current proportion-scaled bounds.
// This is a procedural starter rig, not MakeHuman's full weighted rig.
const clamp=(x,min,max)=>Math.max(min,Math.min(max,x));
const tau=Math.PI*2;
const mix=(a,b,u)=>a+(b-a)*u;
const cycle=x=>((x%1)+1)%1;
const smoothstep=x=>x*x*(3-2*x);
export const GOLD_SRC_RIG_REVISION=7;
// One cycle moves the root this far in world space for a 1.8 m actor.
// The stance foot moves backwards at constant speed relative to that root.
export const WALK_STRIDE_METRES=.80;
export function walkFoot(phase,run=false){
  const u=cycle(phase),stance=run?.52:.62,span=run?.37:.276,lift=run?.095:.045;
  if(u<stance)return {forward:mix(span/2,-span/2,u/stance),lift:0,planted:true};
  const swing=(u-stance)/(1-stance);
  return {forward:mix(-span/2,span/2,smoothstep(swing)),lift:lift*Math.sin(Math.PI*swing)**2,planted:false};
}
// Two-link sagittal IK; +Y is model forward, +Z is up. The thigh
// goes forwards at the knee; the shin folds back. A zero world foot
// pitch keeps the boot sole parallel to the floor during contact.
export function solveLeg(y,z,thighLength,shinLength,shinRest=0){
  const raw=Math.hypot(y,z),d=clamp(raw,.001,thighLength+shinLength-.001);
  const thigh=Math.atan2(y,-z)+Math.acos(clamp((thighLength**2+d*d-shinLength**2)/(2*thighLength*d),-1,1));
  const bend=-Math.acos(clamp((d*d-thighLength**2-shinLength**2)/(2*thighLength*shinLength),-1,1));
  const shin=bend-shinRest;
  return {thigh,shin,foot:-thigh-shin};
}
export function createRig(parts,{extended=false}={}) {
  const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
  for(const p of parts)for(let i=0;i<p.positions.length;i++){if(p.meshNames[Math.floor(i/3)]==='felinid-tail')continue;const k=i%3;lo[k]=Math.min(lo[k],p.positions[i]);hi[k]=Math.max(hi[k],p.positions[i]);}
  const h=hi[2]-lo[2],cx=(lo[0]+hi[0])/2,cy=(lo[1]+hi[1])/2;
  if(!Number.isFinite(h)||h<20||h>150)throw new Error('Пропорции вне диапазона рига');
  const bottom=lo[2],bones=[];
  function add(name,parent,x,y,z){const world=[cx+x*h,cy+y*h,bottom+z*h];const p=parent<0?[0,0,0]:bones[parent].world;
   bones.push({name,parent,world,local:world.map((v,k)=>v-p[k]),scale:[.01,.01,.01,.001,.001,.001]});return bones.length-1;}
  const root=add('Bip01',-1,0,0,0),pelvis=add('Bip01 Pelvis',root,0,0,.49),spine=add('Bip01 Spine',pelvis,0,0,.60),chest=add('chest',spine,0,0,.73),head=add('head',chest,0,0,.86);
  const hasTail=parts.some(p=>p.meshNames.includes('felinid-tail'));
  const tail=hasTail?add('tail',pelvis,0,-.09,.49):-1;
  const sides={};
  for(const sign of [-1,1]){
   const name=sign===-1?'l':'r';
   const upper=add(name+'_arm',chest,.105*sign,0,.76),fore=add(name+'_fore',upper,.205*sign,0,.665),hand=add(name+'_hand',fore,.29*sign,.004,.59);
   const thigh=add(name+'_thigh',pelvis,.065*sign,0,.47),shin=add(name+'_shin',thigh,.07*sign,0,.26),foot=add(name+'_foot',shin,.07*sign,.025,.045);
   sides[sign]={upper,fore,hand,thigh,shin,foot};
  }
  function assign(x,y,z,meshName){
    const nx=(x-cx)/h,nz=(z-bottom)/h,side=sides[nx<0?-1:1];
    if(meshName==='felinid-tail')return tail>=0?tail:pelvis;
    if(nz>.83||meshName==='eyes'||meshName==='robot-head'||meshName.startsWith('hair-'))return head;
    if(meshName==='classicBottom'&&nz>(extended?.48:.22))return pelvis;
    if(nz<.48){if(nz<.09)return side.foot;if(nz<.27)return side.shin;return side.thigh;}
    // Outstretched hands and arm vertices in the A-pose.
    if(Math.abs(nx)>.12&&nz>.49&&nz<.81){
      if(Math.abs(nx)>.27)return side.hand;
      if(Math.abs(nx)>.19)return side.fore;
      return side.upper;
    }
    if(nz<.58)return pelvis;if(nz<.71)return spine;return chest;
  }
  // Authored contact poses, isolated from editable bind pose. Keep both
  // boots grounded in idle and leave only subtle breathing/weight shifts.
  function idleChannels(bone,frame){
    const t=frame/24*tau,a=Math.sin(t),v=[0,0,0,0,0,0];
    if(bone===tail)v[5]=.065*a;
    if(bone===spine)v[3]=.012*a;
    if(bone===head){v[3]=-.012*a;v[5]=.025*a;}
    // Lower the hips just enough to permit a relaxed flexed knee.
    const hipDrop=.006*h;
    if(bone===pelvis)v[2]=-hipDrop;
    for(const sign of [-1,1]){
      const limb=sides[sign];
      if(bone===limb.upper){v[4]=sign*(.71+.018*a);v[3]=-.035+.015*a;}
      if(bone===limb.fore){v[3]=.15;v[5]=-sign*.045;}
      if(bone===limb.hand)v[3]=-.04;
      const leg=legPose(limb,0,0,hipDrop);
      if(bone===limb.thigh)v[3]=leg.thigh;
      if(bone===limb.shin)v[3]=leg.shin;
      if(bone===limb.foot)v[3]=leg.foot;
    }
    return v;
  }
  function legPose(limb,forward,lift,drop){
    const shin=bones[limb.shin].local,foot=bones[limb.foot].local;
    const l1=Math.hypot(shin[1],shin[2]),l2=Math.hypot(foot[1],foot[2]);
    // The lateral offset of the knee is small and preserved by the
    // bind pose; solve only the forward and vertical coordinates.
    return solveLeg(shin[1]+foot[1]+forward,shin[2]+foot[2]+lift+drop,l1,l2,Math.atan2(foot[1],-foot[2]));
  }
  function gait(bone,frame,run){
    const u=frame/24,t=u*tau,v=idleChannels(bone,frame);
    const hipDrop=(run?.067:.041)*h-(run?.012:.006)*h*Math.cos(t*2);
    if(bone===pelvis)v[2]=-hipDrop;
    if(bone===chest){v[5]=.055*Math.cos(t);v[3]=run?-.095:-.035;}
    if(bone===tail)v[5]=.16*Math.sin(t);
    for(const sign of [-1,1]){
      const limb=sides[sign],phase=cycle(u+(sign>0?.5:0)),foot=walkFoot(phase,run);
      const leg=legPose(limb,foot.forward*h,foot.lift*h,hipDrop);
      if(bone===limb.thigh)v[3]=leg.thigh;
      if(bone===limb.shin)v[3]=leg.shin;
      if(bone===limb.foot)v[3]=leg.foot+(foot.planted?0:.13*Math.sin(Math.PI*(phase-(run?.52:.62))/(run?.48:.38)));
      // Arm swing is opposite the leading leg, not a simultaneous march.
      if(bone===limb.upper){v[3]=-.23*Math.cos(phase*tau)*(run?1.8:1);v[4]=sign*.70;}
      if(bone===limb.fore)v[3]=.18+(run?.48:.09)*(1-Math.cos(phase*tau))*.5;
    }
    return v;
  }
  function air(bone,frame){
    const v=idleChannels(bone,frame);
    if(bone===chest)v[3]=.08;
    for(const sign of [-1,1]){
      const s=sides[sign];
      if(bone===s.thigh)v[3]=sign>0?.35:-.24;
      if(bone===s.shin)v[3]=-.70;
      if(bone===s.foot)v[3]=.15;
      if(bone===s.upper){v[3]=.45;v[4]=0;}
      if(bone===s.fore)v[3]=.60;
    }
    return v;
  }
  function kneel(bone,frame){
    const v=idleChannels(bone,frame);
    if(bone===pelvis)v[2]=-h*.255;
    if(bone===chest)v[3]=-.12;
    for(const sign of [-1,1]){
      const s=sides[sign];
      if(bone===s.thigh)v[3]=sign>0?1.4:-.10;
      if(bone===s.shin)v[3]=sign>0?-1.40:-1.5;
      if(bone===s.foot)v[3]=.12;
      if(bone===s.upper)v[3]=.25;
      if(bone===s.fore)v[3]=.57;
    }
    return v;
  }
  function gesture(bone,frame){
    const v=idleChannels(bone,frame),phase=(1-Math.cos(frame/24*Math.PI*2))*.5,right=sides[1];
    // Small non-combat explanatory / interaction gesture. The endpoints
    // coincide with idle so switching back does not introduce a hard snap.
    if(bone===right.upper){v[3]=.48*phase;v[4]=.71-.17*phase;}
    if(bone===right.fore)v[3]=.15+.68*phase;
    if(bone===right.hand)v[5]=-.12*phase;
    if(bone===head)v[3]+=.10*phase;
    if(bone===chest)v[5]+=.035*phase;
    return v;
  }
  const idle={name:'idle',fps:12,frames:25,activity:1,channels:idleChannels},walk={name:'walk',fps:24,frames:25,activity:3,channels:(b,f)=>gait(b,f,false)};
  const sequences=[idle,walk,{...walk,name:'run',fps:32,activity:4,channels:(b,f)=>gait(b,f,true)},
    {...idle,name:'gesture',activity:1,channels:gesture},
    {...walk,name:'crouch',activity:17,channels:(b,f)=>{const v=gait(b,f,false);if(b===pelvis)v[2]-=5;return v;}},
    {...idle,name:'crouch_idle',activity:18,channels:kneel},
    {...idle,name:'hop',activity:7,channels:air},
    {...idle,name:'leap',activity:8,channels:air},
    {...idle,name:'fall',activity:9,channels:air},
    {...idle,name:'land',activity:10},
    {...idle,name:'kneel',activity:18,channels:kneel}];
  if(extended){
    // Additional noncombat station actions. Historical indices 0–10 stay
    // unchanged and all cyclic endpoints coincide; seated poses are used
    // only with an authored seat anchor, never in empty space.
    function work(bone,frame){const v=idleChannels(bone,frame),t=frame/24*tau,phase=(1-Math.cos(t))*.5,r=sides[1],l=sides[-1];if(bone===chest)v[3]=-.07-.025*phase;if(bone===head)v[3]=.12+.035*Math.sin(t);if(bone===r.upper){v[3]=.37+.08*phase;v[4]=.54;}if(bone===r.fore)v[3]=.68+.14*Math.sin(t);if(bone===l.upper){v[3]=.24;v[4]=-.58;}if(bone===l.fore)v[3]=.52;return v;}
    function listen(bone,frame){const v=idleChannels(bone,frame),t=frame/24*tau;if(bone===head){v[3]=.045-.055*Math.cos(t);v[5]=.018*Math.sin(t);}if(bone===chest)v[3]=.025*Math.sin(t);return v;}
    function turn(bone,frame){const v=idleChannels(bone,frame),t=frame/24*tau;for(const sign of [-1,1]){const s=sides[sign],lift=Math.max(0,sign*Math.sin(t))*.025*h,leg=legPose(s,0,lift,.006*h);if(bone===s.thigh)v[3]=leg.thigh;if(bone===s.shin)v[3]=leg.shin;if(bone===s.foot)v[3]=leg.foot;}return v;}
    // Art-only crouch and seats use a planted ankle solution rather than
    // translating a legacy kneel below the floor. Seat pelvis travels back
    // toward the physical bench; ankle world coordinates stay planted.
    function lowPose(bone,frame,{drop,back=0,forward=0,lift=0,step=false,seat=false,blend=1}){
      const v=idleChannels(bone,frame);
      if(bone===pelvis){v[2]=-drop;v[1]=-back;}
      if(bone===chest)v[3]=-.12*blend;
      for(const sign of [-1,1]){
        const s=sides[sign],phase=cycle(frame/24+(sign>0?.5:0)),contact=step?walkFoot(phase,false):null;
        const leg=legPose(s,back+forward+(contact?contact.forward*h*.50:0),lift+(contact?contact.lift*h*.55:0),drop);
        if(bone===s.thigh)v[3]=leg.thigh;
        if(bone===s.shin)v[3]=leg.shin;
        if(bone===s.foot)v[3]=leg.foot;
        if(bone===s.upper){v[3]=mix(v[3],seat?.22:-.08,blend);v[4]=mix(v[4],sign*.81,blend);}
        if(bone===s.fore)v[3]=.15+(seat?.30:.16)*blend;
      }
      return v;
    }
    function crouchIdle(bone,frame){return lowPose(bone,frame,{drop:h*.19});}
    function crouchWalk(bone,frame){return lowPose(bone,frame,{drop:h*(.17-.005*Math.cos(frame/24*tau*2)),step:true});}
    function sitAt(bone,frame,u){return lowPose(bone,frame,{drop:h*(.006+.184*u),back:h*.16*u,seat:true,blend:u});}
    function sit(bone,frame){return sitAt(bone,frame,1);}
    function rise(bone,frame){return sitAt(bone,frame,1-smoothstep(frame/24));}
    function sitDown(bone,frame){return sitAt(bone,frame,smoothstep(frame/24));}
    sequences[4]={...sequences[4],channels:crouchWalk};
    sequences[5]={...sequences[5],channels:crouchIdle};
    sequences.push({...idle,name:'work',channels:work},{...idle,name:'listen',channels:listen},{...idle,name:'turn',channels:turn},{...idle,name:'sit',channels:sit},{...idle,name:'rise',channels:rise},{...idle,name:'sit_down',channels:sitDown});
  }
  function localVertex(position,bone){return position.map((v,k)=>v-bones[bone].world[k]);}
  function encodedChannel(seq,bone,channel) {
    const scale=bones[bone].scale[channel];return Array.from({length:seq.frames},(_,f)=>clamp(Math.round(seq.channels(bone,f)[channel]/scale),-32768,32767));
  }
  return{bones,sequences,assign,localVertex,encodedChannel,lo,hi};
}

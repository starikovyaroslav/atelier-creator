// The Atelier mesh is an authored A-pose without a rig. Derive a conservative
// single-bone GoldSrc skeleton from its current proportion-scaled bounds.
// This is a procedural starter rig, not MakeHuman's full weighted rig.
const clamp=(x,min,max)=>Math.max(min,Math.min(max,x));
export function createRig(parts) {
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
    if(meshName==='classicBottom'&&nz>.22)return pelvis;
    if(nz<.48){if(nz<.09)return side.foot;if(nz<.27)return side.shin;return side.thigh;}
    // Outstretched hands and arm vertices in the A-pose.
    if(Math.abs(nx)>.12&&nz>.49&&nz<.81){
      if(Math.abs(nx)>.27)return side.hand;
      if(Math.abs(nx)>.19)return side.fore;
      return side.upper;
    }
    if(nz<.58)return pelvis;if(nz<.71)return spine;return chest;
  }
  // Approximate the source Hive rig.js pose coefficients with the GoldSrc
  // one-bone-per-vertex limit. The editor's A-pose is not the gameplay idle.
  function idleChannels(bone,frame){
    const t=frame/24*Math.PI*2,a=Math.sin(t),v=[0,0,0,0,0,0];
    if(bone===tail)v[5]=.075*a;
    if(bone===spine)v[3]=.018*a;if(bone===head){v[3]=-.018*a;v[5]=.04*Math.sin(t*.999);}
    for(const sign of [-1,1]){
      const s=sides[sign];
      if(bone===s.upper)v[4]=sign*.48;
      if(bone===s.fore)v[3]=.12;
    }
    return v;
  }
  function gait(bone,frame,run){
    const t=frame/24*Math.PI*2,a=Math.sin(t)*(run?.72:.48),v=idleChannels(bone,frame);
    if(bone===pelvis)v[2]=h*.007*Math.abs(Math.sin(t));
    if(bone===chest)v[5]=a*.08;if(bone===tail)v[5]=.19*a;
    for(const sign of [-1,1]){
      const s=sides[sign],wave=a*sign;
      if(bone===s.thigh)v[3]=-wave;
      if(bone===s.shin)v[3]=-.9*Math.max(0,-wave);
      if(bone===s.upper)v[3]=.7*wave;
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
    if(bone===right.upper){v[3]=-.40*phase;v[4]=.48-.12*phase;}
    if(bone===right.fore)v[3]=.12+.68*phase;
    if(bone===right.hand)v[5]=-.12*phase;
    if(bone===head)v[3]+=.10*phase;
    if(bone===chest)v[5]+=.035*phase;
    return v;
  }
  const idle={name:'idle',fps:12,frames:25,activity:1,channels:idleChannels},walk={name:'walk',fps:16,frames:25,activity:3,channels:(b,f)=>gait(b,f,false)};
  const sequences=[idle,walk,{...walk,name:'run',fps:22,activity:4,channels:(b,f)=>gait(b,f,true)},
    {...idle,name:'gesture',activity:1,channels:gesture},
    {...walk,name:'crouch',activity:17,channels:(b,f)=>{const v=gait(b,f,false);if(b===pelvis)v[2]-=5;return v;}},
    {...idle,name:'crouch_idle',activity:18,channels:kneel},
    {...idle,name:'hop',activity:7,channels:air},
    {...idle,name:'leap',activity:8,channels:air},
    {...idle,name:'fall',activity:9,channels:air},
    {...idle,name:'land',activity:10},
    {...idle,name:'kneel',activity:18,channels:kneel}];
  function localVertex(position,bone){return position.map((v,k)=>v-bones[bone].world[k]);}
  function encodedChannel(seq,bone,channel) {
    const scale=bones[bone].scale[channel];return Array.from({length:seq.frames},(_,f)=>clamp(Math.round(seq.channels(bone,f)[channel]/scale),-32768,32767));
  }
  return{bones,sequences,assign,localVertex,encodedChannel,lo,hi};
}

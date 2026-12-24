import assert from 'node:assert/strict';
import {test} from 'node:test';
import {createRig,walkFoot,solveLeg,WALK_STRIDE_METRES} from '../../src/goldsrc/rig.mjs';

test('stance socket travels linearly opposite root; swing lifts and closes cycle',()=>{
 const samples=Array.from({length:1001},(_,i)=>walkFoot(i/1000));
 assert.equal(samples[0].lift,0);assert.deepEqual(samples[0],samples.at(-1));
 assert(samples.every(x=>x.planted?x.lift===0:x.lift>=0&&x.lift<=.045));
 const stride=.276*1.8/.62;
 assert(Math.abs(stride-WALK_STRIDE_METRES)<.005);
 for(let i=1;i<620;i++)assert(Math.abs((samples[i].forward-samples[i-1].forward)+.276/.62/1000)<1e-9);
 assert(samples.some(x=>x.lift>.04));
});
test('two-link IK maintains ankle position and flat planted boot',()=>{
 const l1=.21,l2=Math.hypot(.025,.215),rest=Math.atan2(.025,.215);
 for(let f=0;f<24;f++){
  const u=f/24,con=walkFoot(u),drop=.041-.006*Math.cos(u*4*Math.PI);
  const y=.025+con.forward,z=-.425+con.lift+drop;
  const a=solveLeg(y,z,l1,l2,rest);
  const shin=a.thigh+a.shin+rest;
  assert(Math.hypot(y-(l1*Math.sin(a.thigh)+l2*Math.sin(shin)),z-(-l1*Math.cos(a.thigh)-l2*Math.cos(shin)))<.001);
  assert(Math.abs(a.thigh+a.shin+a.foot)<1e-8);
  assert(a.shin<=0);
 }
});
test('model rig lowers arms and retains historical stable sequence indices',()=>{
 const rig=createRig([{positions:[-21,0,0,21,0,70,0,8,20],meshNames:['body','body','body']}]);
 const [idle,walk,run,gesture]=rig.sequences;
 assert.deepEqual(rig.sequences.map(s=>s.name),['idle','walk','run','gesture','crouch','crouch_idle','hop','leap','fall','land','kneel']);
 const upper=rig.bones.findIndex(b=>b.name==='r_arm');
 assert(idle.channels(upper,0)[4]>.65);
 for(const seq of [idle,walk,run,gesture]){
  for(let b=0;b<rig.bones.length;b++)for(let ch=0;ch<6;ch++){
   const frames=rig.encodedChannel(seq,b,ch);
   assert.equal(frames.length,25);assert(Math.abs(frames[0]-frames.at(-1))<=1);
   assert(frames.every(Number.isFinite));
  }
 }
});
test('art cast maintains legacy ABI and authored work/listen/turn/sit transitions',()=>{
 const geometry=[{positions:[-21,0,0,21,0,70,0,8,20],meshNames:['body','body','body']}];
 const base=createRig(geometry),extended=createRig(geometry,{extended:true});
 assert.deepEqual(extended.sequences.slice(0,11).map(s=>s.name),base.sequences.map(s=>s.name));
 assert.deepEqual(extended.sequences.slice(11).map(s=>s.name),['work','listen','turn','sit','rise','sit_down']);
 for(let b=0;b<extended.bones.length;b++)for(let c=0;c<6;c++){
  for(const seq of extended.sequences.slice(11,15)){const f=extended.encodedChannel(seq,b,c);assert.equal(f.length,25);assert(Math.abs(f[0]-f.at(-1))<=1);assert(f.every(Number.isFinite));}
  const idle=extended.encodedChannel(extended.sequences[0],b,c)[0],sit=extended.encodedChannel(extended.sequences[14],b,c)[0],rise=extended.encodedChannel(extended.sequences[15],b,c),down=extended.encodedChannel(extended.sequences[16],b,c);
  assert(Math.abs(rise[0]-sit)<=1);assert(Math.abs(rise.at(-1)-idle)<=1);assert(Math.abs(down[0]-idle)<=1);assert(Math.abs(down.at(-1)-sit)<=1);
 }
});
test('art crouch, seated and rising poses keep both actual ankle endpoints and boot pitch on floor',()=>{
 const r=createRig([{positions:[-21,0,0,21,0,70,0,8,20],meshNames:['body','body','body']}],{extended:true});
 const pelvis=r.bones.findIndex(b=>b.name==='Bip01 Pelvis');
 for(const [id,step] of [[4,true],[5,false],[14,false],[15,false],[16,false]])for(let f=0;f<25;f++){
  const seq=r.sequences[id],hip=seq.channels(pelvis,f);
  for(const side of ['l','r']){
   const [th,sh,ft]=['thigh','shin','foot'].map(n=>r.bones.findIndex(b=>b.name===side+'_'+n));
   const a=seq.channels(th,f)[3],b=seq.channels(sh,f)[3],c=seq.channels(ft,f)[3],s=r.bones[sh].local,t=r.bones[ft].local;
   const z=hip[2]+s[1]*Math.sin(a)+s[2]*Math.cos(a)+t[1]*Math.sin(a+b)+t[2]*Math.cos(a+b);
   const rest=s[2]+t[2],phase=((f/24+(side==='r'?.5:0))%1+1)%1,contact=step?walkFoot(phase,false):{lift:0,planted:true};
   assert(Math.abs(z-rest-contact.lift*70*.55)<.07,'ankle height '+seq.name+' '+side+' '+f);
   assert(Math.abs(a+b+c)<.001,'boot pitch '+seq.name);
  }
 }
});
test('art trouser vertices follow leg bones at the knee while retaining pelvis at waistband',()=>{
 const geometry=[{positions:[-21,0,0,21,0,70,0,8,20],meshNames:['body','body','body']}];
 const r=createRig(geometry,{extended:true}),base=createRig(geometry);
 for(const [z,bone] of [[.25,'r_shin'],[.38,'r_thigh'],[.53,'Bip01 Pelvis']])assert.equal(r.bones[r.assign(5,0,z*70,'classicBottom')].name,bone);
 assert.equal(base.bones[base.assign(5,0,.38*70,'classicBottom')].name,'Bip01 Pelvis');
});

import {readFileSync,writeFileSync} from 'node:fs';import{createVoxR44Motion,validateVoxR44}from'../../view/vox-r44-team.mjs';const D=process.env.R44_BASE_DIST;if(!D||!process.env.R44_PROOF_OUT)throw Error('R44_BASE_DIST and R44_PROOF_OUT required');const dir=D+'/xash/worlds/hive/epilogue/r37b';const m=JSON.parse(readFileSync(dir+'/manifest.json')).models.find(x=>x.style==='tithe-worker-late37b');const policy=validateVoxR44(m,readFileSync(dir+'/'+m.file));const make=phase=>({chapter:'vox',used:phase==='fault'?{}:phase==='await'?{'open-vox':true,'diagnose-vox':true,'take-module':true,'repair-vox':true}:{'open-vox':true,'diagnose-vox':true,'take-module':true,'repair-vox':true,'check-signal':true},decisions:{},finished:false});const fault=make('fault'),awaited=make('await'),verified=make('verified'),out={};
for(const dt of [24,60,125,137]){
 let tick=createVoxR44Motion(policy,fault),s=fault,prior=null,records=[],now=0,awaitAt=-1,verifyAt=-1,nearAt=-1;
 for(let j=0;j<90*1000/dt;j++){
  if(awaitAt<0&&now>5000&&prior?.mode==='walk'){awaitAt=j;s=awaited;}
  if(verifyAt<0&&s===awaited&&prior?.settled&&prior.x===-9&&now>15000){verifyAt=j;s=verified;}
  if(nearAt<0&&now>17000&&prior?.mode==='walk')nearAt=j;
  const player=nearAt>=0&&j<nearAt+Math.ceil(1600/dt)?{x:prior?.x??-10,y:3,z:-16.7}:null;
  const talking=s===verified&&prior?.settled&&now>30000&&now<34000;
  const p=tick(now,{state:s,player:talking?{x:-12,y:3,z:-15.3}:player,talking});records.push({now,...p});prior=p;now+=dt;
 }
 out[dt]={records,awaitAt,verifyAt,nearAt};
}writeFileSync(process.env.R44_PROOF_OUT+'/controller-traces.json',JSON.stringify(out)+'\n');

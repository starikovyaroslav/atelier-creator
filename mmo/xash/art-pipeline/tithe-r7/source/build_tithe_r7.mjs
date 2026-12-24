import {join,resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {mkdir,writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {encodeGoldSrcModel} from '../../../../../src/goldsrc/mdl.mjs';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const out=resolve(process.env.HIVE_TITHE_R7_OUT||join(root,'xash/worlds/hive/tithe/r7-visuals'));
const proof=join(root,'proof');
await mkdir(out,{recursive:true});await mkdir(proof,{recursive:true});
const add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i]), mul=(a,s)=>a.map(v=>v*s);
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const norm=a=>{const n=Math.hypot(...a);if(n<1e-8)throw Error('degenerate primitive');return mul(a,1/n)};
const midpoint=(a,b)=>mul(add(a,b),.5), hash=x=>createHash('sha256').update(x).digest('hex');
const ANCHOR_Y=1.47, U=36;
const state={
 idle:{heading:'ОЖИДАНИЕ',sub:'А–17 / ОДНА ПАРТИЯ',scheme:'amber',pointer:173,cradle:'left',lever:'up',record:false,latch:'open',seal:'none'},
 zeroed:{heading:'НУЛЬ 0.00',sub:'ПЛАТФОРМА ПУСТА',scheme:'mint',pointer:145,cradle:'left',lever:'zero',record:false,latch:'open',seal:'none'},
 reading:{heading:'1.00 НОРМЫ',sub:'ВЕС ПАРТИИ А–17',scheme:'amber',pointer:45,cradle:'platform',lever:'read',record:false,latch:'open',seal:'none'},
 recorded:{heading:'1.00 ЗАПИСАНО',sub:'ДОКАЗАТЕЛЬСТВО',scheme:'mint',pointer:45,cradle:'platform',lever:'read',record:true,latch:'open',seal:'none'},
 report:{heading:'УДЕРЖАНИЕ',sub:'ПЕЧАТЬ ВЕДОМСТВА',scheme:'red',pointer:45,cradle:'platform',lever:'read',record:true,latch:'hold',seal:'official'},
 redistribute:{heading:'ЖИТЕЛЯМ',sub:'РАСПРЕДЕЛЕНИЕ',scheme:'mint',pointer:45,cradle:'platform',lever:'read',record:true,latch:'release',seal:'resident'},
 negotiated:{heading:'СОГЛАСОВАНО',sub:'ДВЕ ПЕЧАТИ',scheme:'neutral',pointer:45,cradle:'platform',lever:'read',record:true,latch:'joint',seal:'dual'},
 pending:{heading:'ОЖИДАНИЕ',sub:'ДЕСЯТИНА VII',scheme:'amber',seal:'none'}
};
const MATS=[
 ['iron',[46,55,53],12],['steel',[78,87,81],15],['brass',[146,112,62],18],['dark',[23,30,30],20],['crate',[100,103,71],23],
 ['clasp',[98,77,46],28],['paper',[174,161,122],34],['ink',[54,45,34],36],['redseal',[119,43,34],40],['mintseal',[49,125,94],41]
];
function paint(spec,fullbright=false){const rgba=new Uint8Array(execFileSync('python3',[join(root,'source/paint_tithe.py'),JSON.stringify(spec)],{maxBuffer:1048576}));if(rgba.length!==spec.width*spec.height*4)throw Error('texture size mismatch');return{width:spec.width,height:spec.height,rgba,masked:false,fullbright};}
function meshScene(kind,mode){
 const meshes=[],components=[],textures=[],texNames={};
 const tex=(name,spec,fullbright=false)=>{if(texNames[name]!==undefined)return texNames[name];const t=paint(spec,fullbright);let idx=textures.length;textures.push(t);texNames[name]=idx;return idx;};
 for(const [name,rgb,seed] of MATS)tex(name,{kind:'material',rgb,seed,width:64,height:64});
 tex('stripes',{kind:'stripe',width:64,height:32});
 tex('lampAmber',{kind:'lamp',rgb:[225,157,49],width:16,height:16},true);
 tex('lampMint',{kind:'lamp',rgb:[115,237,157],width:16,height:16},true);
 tex('lampRed',{kind:'lamp',rgb:[218,69,34],width:16,height:16},true);
 tex('lampOff',{kind:'lamp',rgb:[45,52,46],width:16,height:16});
 tex('crateID',{kind:'plate',lines:['А–17','ПРОВИЗИЯ / 01'],scheme:'amber',width:256,height:128},true);
 tex('statePlate',{kind:'plate',lines:[state[mode].heading,state[mode].sub],scheme:state[mode].scheme,width:256,height:128},true);
 tex('titlePlate',{kind:'plate',lines:kind==='scale'?['ВЕСОВАЯ','ЕДИНИЦА / VII']:['РЕЕСТР VII','ДЕСЯТИНА'],scheme:'neutral',width:256,height:128},true);
 tex('dial',{kind:'dial',width:192,height:192},true);
 tex('proofSlip',{kind:'paper',lines:['А–17','1.00 НОРМЫ','ЗАПИСАНО'],width:256,height:192,seed:7});
 tex('folioLeft',{kind:'paper',lines:['ДЕСЯТИНА VII',mode==='pending'?'ОЖИДАЕТСЯ':'А–17 / 1.00',mode==='pending'?'НЕТ ЗАПИСИ':'ПАРТИЯ 01'],width:256,height:192,seed:9});
 tex('folioRight',{kind:'paper',lines:[state[mode].heading,state[mode].sub,'СМЕНА VII'],width:256,height:192,seed:11});
 tex('oneNorm',{kind:'plate',lines:['1.00','НОРМА А–17'],scheme:'mint',width:128,height:128},true);
 const uvDefault=[[0,0],[1,0],[1,1],[0,1]];
 function mesh(name,verts,faces,material,semantic=name){
  const pos=[],nrm=[],uv=[],indices=[];
  let lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
  for(const face of faces){
   let pts=face.ids.map(i=>verts[i]);let uvs=face.uv||uvDefault;
   const n=norm(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])));
   for(let j=0;j<pts.length;j++){
    const p=pts[j];lo=lo.map((v,i)=>Math.min(v,p[i]));hi=hi.map((v,i)=>Math.max(v,p[i]));
    pos.push(p[0]*U,-p[2]*U,(p[1]-ANCHOR_Y)*U);
    nrm.push(n[0],-n[2],n[1]);uv.push(...(uvs[j]||[0,0]));
   }
   const k=pos.length/3-pts.length;
   for(let i=1;i<pts.length-1;i++)indices.push(k,k+i,k+i+1);
  }
  if(!indices.length)throw Error('empty geometry '+name);
  meshes.push({name,position:Float32Array.from(pos),normal:Float32Array.from(nrm),uv:Float32Array.from(uv),indices:Uint32Array.from(indices),texture:texNames[material]});
  components.push({name,semantic,material,triangles:indices.length/3,min:lo,max:hi});
 }
 function box(name,c,size,mat,sem=name,axes=null){
  const [wx,hy,dz]=size.map(v=>v*.5),basis=axes||[[1,0,0],[0,1,0],[0,0,1]];
  const v=[];for(const z of [-1,1])for(const y of [-1,1])for(const x of [-1,1])v.push(add(c,add(add(mul(basis[0],x*wx),mul(basis[1],y*hy)),mul(basis[2],z*dz))));
  const q=[[0,2,3,1],[4,5,7,6],[0,4,6,2],[1,3,7,5],[0,1,5,4],[2,6,7,3]];
  for(const f of q){const a=v[f[0]],b=v[f[1]],z=v[f[2]],mid=mul(f.map(i=>v[i]).reduce(add),.25);if(dot(cross(sub(b,a),sub(z,a)),sub(mid,c))<0)f.reverse();}
  mesh(name,v,q.map(ids=>({ids})),mat,sem);
 }
 function front(name,x,y,z,w,h,mat,sem=name){
  const v=[[x-w/2,y-h/2,z],[x+w/2,y-h/2,z],[x+w/2,y+h/2,z],[x-w/2,y+h/2,z]];
  mesh(name,v,[{ids:[0,1,2,3]}],mat,sem);
 }
 function discFront(name,x,y,z,r,mat,sem=name,n=24){
  const v=[[x,y,z]],faces=[];
  for(let i=0;i<n;i++){const a=i*2*Math.PI/n;v.push([x+r*Math.cos(a),y+r*Math.sin(a),z]);}
  for(let i=0;i<n;i++){const j=(i+1)%n,a=i*2*Math.PI/n,b=j*2*Math.PI/n;faces.push({ids:[0,i+1,j+1],uv:[[.5,.5],[.5+.5*Math.cos(a),.5+.5*Math.sin(a)],[.5+.5*Math.cos(b),.5+.5*Math.sin(b)]]});}
  mesh(name,v,faces,mat,sem);
 }
 function plate(name,x,y,z,w,h,mat,sem=name){
  box(name+'_back',[x,y,z-.025],[w+.065,h+.065,.055],'dark',sem);
  box(name+'_bezel',[x,y,z+.004],[w+.025,h+.025,.018],'brass',sem);
  front(name,x,y,z+.015,w,h,mat,sem);
 }
 function beam(name,a,b,w,d,mat,sem=name){
  const v=norm(sub(b,a));let u=norm(cross(v,Math.abs(v[2])<.9?[0,0,1]:[1,0,0]));let n=norm(cross(u,v));
  box(name,midpoint(a,b),[w,Math.hypot(...sub(b,a)),d],mat,sem,[u,v,n]);
 }
 function cyl(name,a,b,r1,r2,mat,sem=name,n=12){
  const dir=norm(sub(b,a)),u=norm(cross(Math.abs(dir[2])<.90?[0,0,1]:[1,0,0],dir)),v=norm(cross(dir,u));
  const verts=[];for(const [c,r] of [[a,r1],[b,r2]])for(let i=0;i<n;i++)verts.push(add(c,add(mul(u,Math.cos(i*2*Math.PI/n)*r),mul(v,Math.sin(i*2*Math.PI/n)*r))));
  verts.push(a,b);const faces=[];for(let i=0;i<n;i++){let j=(i+1)%n;faces.push({ids:[i,j,n+j,n+i]},{ids:[2*n,j,i],uv:[[.5,.5],[1,0],[0,0]]},{ids:[2*n+1,n+i,n+j],uv:[[.5,.5],[0,0],[1,0]]});}
  mesh(name,verts,faces,mat,sem);
 }
 const bolt=(x,y,z)=>cyl('captive_hex_bolt',[x,y,z-.012],[x,y,z+.022],.027,.023,'brass','fastener',6);
 function facePanel(w,d,sem){
  box('south_cladding',[0,.72,d/2+.011],[w-.11,1.22,.025],'iron',sem);
  box('bottom_sill',[0,.14,d/2+.032],[w-.08,.09,.055],'dark',sem);
  box('top_sill',[0,1.27,d/2+.028],[w-.08,.095,.045],'brass',sem);
  for(const side of [-1,1]){
   const x=side*(w/2-.14);
   box('vertical_iron_stile',[x,.73,d/2+.034],[.12,1.12,.06],'steel',sem);
   for(const y of [.23,.64,1.10])bolt(x,y,d/2+.068);
   // Gothic-industrial stiffener motif, not franchise heraldry.
   beam('chevron_brace',[x,.25,d/2+.036],[side*(w/2-.39),.72,d/2+.036],.055,.035,'brass',sem);
  }
 }
 function lamp(name,x,y,z,color,sem){
  cyl(name+'_housing',[x,y,z-.022],[x,y,z+.014],.048,.042,'dark',sem,12);
  cyl(name+'_lens',[x,y,z+.014],[x,y,z+.027],.031,.028,color,sem,12);
 }
 function seal(name,x,y,z,mat,sem){
  // Raised physical metal seal disc and short retaining bracket.
  cyl(name+'_recess',[x,y,z-.023],[x,y,z+.018],.078,.075,'dark',sem,12);
  cyl(name+'_disc',[x,y,z+.018],[x,y,z+.044],.062,.062,mat,sem,12);
  box(name+'_tab',[x,y-.095,z+.013],[.048,.082,.026],'brass',sem);
 }
 function archFrame(x,y,z,w,h,sem){
  box('arch_upright_left',[x-w/2,y-h*.09,z],[.045,h*.85,.045],'brass',sem);
  box('arch_upright_right',[x+w/2,y-h*.09,z],[.045,h*.85,.045],'brass',sem);
  beam('arch_left_slope',[x-w/2,y+h*.32,z],[x,y+h*.59,z],.05,.05,'brass',sem);
  beam('arch_right_slope',[x,y+h*.59,z],[x+w/2,y+h*.32,z],.05,.05,'brass',sem);
  box('arch_crown',[x,y+h*.60,z],[.055,.08,.05],'steel',sem);
 }
 function crate(x,y,z){
  const sem='single_A17_provision_lot';
  box('crate_solid_body',[x,y+.24,z],[.63,.48,.58],'crate',sem);
  for(const yy of [y+.065,y+.415])box('crate_reinforced_band',[x,yy,z],[.665,.055,.61],'dark',sem);
  for(const s of [-1,1]){
   box('crate_vertical_corner',[x+s*.278,y+.24,z+.303],[.045,.457,.035],'brass',sem);
   box('crate_top_cargo_strap',[x+s*.20,y+.486,z],[.055,.024,.60],'clasp',sem);
   box('crate_front_cargo_strap',[x+s*.20,y+.24,z+.306],[.055,.48,.022],'clasp',sem);
   bolt(x+s*.278,y+.39,z+.326);
  }
  plate('crate_identity',x,y+.25,z+.333,.335,.164,'crateID',sem);
  box('crate_pallet_foot_left',[x-.20,y-.023,z],[.12,.044,.48],'dark',sem);
  box('crate_pallet_foot_right',[x+.20,y-.023,z],[.12,.044,.48],'dark',sem);
 }
 function scale(){
  facePanel(2,2.1,'foundation_skin');
  plate('fixed_station_identity',0,.76,1.086,.86,.40,'titlePlate','foundation_skin');
  // two distinct beds physically anchored on the existing solid BSP block.
  box('foundation_mount',[0,1.38,-.04],[1.83,.08,1.82],'iron','scale_mount');
  box('left_cradle',[-.49,1.447,-.12],[.77,.079,1.02],'steel','empty_cradle_or_lot');
  box('cradle_back_stop',[-.49,1.53,-.625],[.77,.12,.07],'dark','empty_cradle_or_lot');
  for(const x of [-.85,-.13])box('cradle_side_stop',[x,1.505,-.12],[.052,.09,.96],'brass','empty_cradle_or_lot');
  const loaded=state[mode].cradle==='platform',platformY=loaded?1.465:1.500;
  box('scale_spring_housing',[.46,1.43,-.12],[.78,.11,.99],'dark','fixed_scale_mechanism');
  box('one_lot_weigh_platform',[.46,platformY,-.12],[.75,.074,.94],'steel','moving_weigh_platform');
  for(const z of [-.50,.26]){
   cyl('scale_spring_visible',[.46,1.39,z],[.46,platformY-.041,z],.055,.055,'brass','scale_support',10);
  }
  // Mechanical reference stop fixed to platform edge, not another provision lot.
  box('reference_zero_stop',[.84,1.51,-.47],[.065,.13,.14],'brass','fixed_zero_reference');
  box('scale_beam_channel',[.05,1.46,.59],[1.78,.12,.16],'dark','fixed_scale_mechanism');
  box('scale_beam_link',[.21,loaded?1.516:1.549,.595],[1.10,.047,.061],'brass','moving_weigh_platform');
  box('beam_zero_reference_notch',[.78,1.538,.65],[.07,.08,.05],'steel','fixed_zero_reference');
  crate(loaded?.46:-.49,(loaded?platformY+.039:1.493)+.025,-.12);
  // Raised state instrument and mechanically coupled dial face.
  box('left_display_column',[-.48,1.44,.75],[.55,.16,.18],'iron','status_instrument');
  plate('scale_state',-.48,1.60,.892,.76,.30,'statePlate','status_instrument');
  archFrame(-.48,1.60,.896,.80,.35,'gothic_brass_frame');
  box('dial_pedestal',[.075,1.67,.68],[.23,.43,.20],'steel','dial_support');
  cyl('dial_outer_housing',[.075,1.965,.66],[.075,1.965,.88],.255,.255,'dark','dial_support',20);
  cyl('dial_bezel',[.075,1.965,.877],[.075,1.965,.898],.247,.247,'brass','dial_support',20);
  discFront('dial_calibrated_zero_and_norm',.075,1.965,.904,.224,'dial','dial_face');
  const a=state[mode].pointer*Math.PI/180;
  const hub=[.075,1.965,.916], tip=add(hub,[Math.cos(a)*.168,Math.sin(a)*.168,0]);
  beam('physical_scale_needle',hub,tip,.018,.012,'brass','moving_dial_needle');
  const sideways=[-Math.sin(a)*.014,Math.cos(a)*.014,0];
  const base=add(hub,mul(sub(tip,hub),.72));
  mesh('needle_arrowhead',[tip,add(base,sideways),sub(base,sideways)],[{ids:[0,1,2],uv:[[.5,1],[0,0],[1,0]]}],'brass','moving_dial_needle');
  cyl('needle_center_pin',[.075,1.965,.911],[.075,1.965,.934],.034,.029,'steel','dial_support',12);
  // Control lever explicitly changes from unset to zero/read position.
  box('zero_control_base',[-.10,1.47,.74],[.15,.12,.16],'iron','control_mechanism');
  const tipLever=state[mode].lever==='up'?[-.10,1.79,.71]:state[mode].lever==='zero'?[-.16,1.57,.82]:[-.06,1.62,.80];
  beam('zero_control_lever',[-.10,1.51,.74],tipLever,.032,.032,'brass','control_lever');
  cyl('zero_control_handle',sub(tipLever,[.045,0,0]),add(tipLever,[.045,0,0]),.038,.036,'dark','control_lever',12);
  // Three recessed validation lights, active light differs by physical operation.
  const active = mode==='idle'?'lampAmber': mode==='report'?'lampRed':'lampMint';
  lamp('zero_verified',-.74,1.20,1.088,mode==='zeroed'?'lampMint':'lampOff','state_lamp');
  lamp('reading_verified',-.58,1.20,1.088,loaded?'lampAmber':'lampOff','state_lamp');
  lamp('proof_or_result',-.42,1.20,1.088,state[mode].record?active:'lampOff','state_lamp');
  // A record slip is physically clipped into the proof tray after recording.
  box('receipt_tray',[-.46,1.48,.41],[.38,.05,.22],'dark','receipt_station');
  if(state[mode].record){
   box('receipt_sheet_back',[-.46,1.55,.51],[.32,.15,.035],'paper','recorded_proof');
   front('receipt_1_norm_record',-.46,1.55,.532,.30,.13,'proofSlip','recorded_proof');
   box('receipt_clip',[-.46,1.615,.538],[.34,.035,.025],'brass','recorded_proof');
  }
  // Physical disposition hardware: captive clasp/dual seal remain on the same one lot.
  if(state[mode].latch==='hold'){
   beam('hold_cross_clasp',[.13,1.96,.21],[.79,1.96,.21],.045,.035,'brass','official_hold_clasp');
   box('hold_lock',[.46,1.90,.264],[.107,.11,.06],'redseal','official_hold_clasp');
   seal('official_custody_seal',.46,1.70,.286,'redseal','official_hold_seal');
  }else if(state[mode].latch==='release'){
   beam('release_clasp_open',[.13,1.72,.23],[.13,1.99,.23],.04,.035,'brass','resident_release_clasp');
   seal('resident_allocation_seal',.44,1.69,.294,'mintseal','resident_allocation');
  }else if(state[mode].latch==='joint'){
   beam('joint_clasp_half_west',[.14,1.93,.23],[.39,1.93,.23],.035,.035,'brass','joint_correction_clasp');
   beam('joint_clasp_half_east',[.53,1.93,.23],[.78,1.93,.23],.035,.035,'brass','joint_correction_clasp');
   seal('joint_civic_seal',.34,1.69,.295,'mintseal','joint_correction_seal');
   seal('joint_official_seal',.57,1.69,.295,'redseal','joint_correction_seal');
  }
 }
 function wedge(name,x,z,w,d,yfront,yback,mat,sem){
  const v=[[x-w/2,1.39,z-d/2],[x+w/2,1.39,z-d/2],[x+w/2,1.39,z+d/2],[x-w/2,1.39,z+d/2],[x-w/2,yback,z-d/2],[x+w/2,yback,z-d/2],[x+w/2,yfront,z+d/2],[x-w/2,yfront,z+d/2]];
  mesh(name,v,[[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]].map(ids=>({ids})),mat,sem);
 }
 function slopedPage(name,x,z,w,d,yfront,yback,material,sem){
  const v=[[x-w/2,yfront,z+d/2],[x+w/2,yfront,z+d/2],[x+w/2,yback,z-d/2],[x-w/2,yback,z-d/2]];
  mesh(name,v,[{ids:[0,1,2,3]}],material,sem);
 }
 function ledger(){
  facePanel(2.8,1.6,'foundation_skin');
  plate('ledger_front_identity',0,.77,.838,1.09,.43,'titlePlate','foundation_skin');
  box('register_mount',[0,1.39,0],[2.65,.08,1.48],'iron','register_mount');
  box('register_mount_lip',[0,1.445,.59],[2.56,.075,.09],'brass','register_mount');
  // Raised ledger cradle holds actual independent left and right sheets.
  wedge('sloped_register_cradle',-.23,-.03,1.76,.99,1.49,1.83,'dark','physical_register');
  wedge('register_hard_cover',-.23,-.03,1.66,.92,1.525,1.865,'brass','physical_register');
  slopedPage('ledger_left_leaf',-.64,-.03,.73,.84,1.548,1.857,'folioLeft','physical_register_paper');
  slopedPage('ledger_right_leaf',.18,-.03,.73,.84,1.548,1.857,'folioRight','physical_register_paper');
  beam('ledger_binding_spine',[-.23,1.553,.42],[-.23,1.871,-.46],.035,.025,'dark','physical_register');
  for(const x of [-.99,.53]){
   beam('register_clip',[x,1.555,.36],[x,1.59,.23],.045,.03,'steel','physical_register');
  }
  box('ledger_back_status_mount',[.24,1.92,-.53],[.30,.52,.11],'steel','status_instrument');
  plate('ledger_result_plate',.24,2.09,-.436,1.12,.38,'statePlate','status_instrument');
  archFrame(.24,2.09,-.427,1.18,.44,'gothic_brass_frame');
  // Physical seal station beside the sloped register, independently labelled.
  box('seal_station',[.91,1.46,.10],[.67,.10,.95],'iron','seal_station');
  box('seal_station_lip',[.91,1.52,.53],[.65,.055,.055],'brass','seal_station');
  function stamp(name,x,z,mat,active){
   const y=1.515;
   cyl(name+'_metal_seal_head',[x,y,z],[x,y+.055,z],.10,.095,mat,'ledger_stamp',12);
   if(active){
    cyl(name+'_handle',[x,y+.055,z],[x,y+.25,z],.052,.035,'brass','ledger_stamp',12);
    cyl(name+'_knob',[x,y+.25,z],[x,y+.30,z],.073,.063,'dark','ledger_stamp',12);
   }else{
    beam(name+'_stowed_handle',[x,y+.055,z],[x+.12,y+.11,z-.04],.046,.046,'brass','ledger_stamp');
   }
  }
  stamp('official_stamp',.82,-.10,'redseal',mode==='report'||mode==='negotiated');
  stamp('resident_stamp',1.08,-.10,'mintseal',mode==='redistribute'||mode==='negotiated');
  // On-page/holder seals turn physical state into a readable registered result.
  if(mode==='report'){
   seal('official_result_seal',.95,1.69,.52,'redseal','official_record');
   box('official_result_document',[.93,1.54,.21],[.31,.025,.32],'paper','official_record');
  }else if(mode==='redistribute'){
   seal('resident_result_seal',.95,1.69,.52,'mintseal','resident_record');
   box('resident_result_document',[.93,1.54,.21],[.31,.025,.32],'paper','resident_record');
  }else if(mode==='negotiated'){
   seal('joint_official_result_seal',.77,1.69,.52,'redseal','joint_correction_record');
   seal('joint_resident_result_seal',1.12,1.69,.52,'mintseal','joint_correction_record');
   box('joint_correction_document_a',[.77,1.54,.22],[.24,.025,.31],'paper','joint_correction_record');
   box('joint_correction_document_b',[1.10,1.54,.22],[.24,.025,.31],'paper','joint_correction_record');
  }
  // Two visible document lamps stay physically distinct; pending has amber only.
  lamp('official_ledger_lamp',-.90,1.43,.71,(mode==='report'||mode==='negotiated')?'lampAmber':'lampOff','ledger_indicator');
  lamp('resident_ledger_lamp',-.73,1.43,.71,(mode==='redistribute'||mode==='negotiated')?'lampMint':'lampOff','ledger_indicator');
  lamp('waiting_ledger_lamp',-.56,1.43,.71,mode==='pending'?'lampAmber':'lampOff','ledger_indicator');
 }
 if(kind==='scale')scale(); else ledger();
 const bounds={min:[Infinity,Infinity,Infinity],max:[-Infinity,-Infinity,-Infinity]};
 for(const c of components){bounds.min=bounds.min.map((v,i)=>Math.min(v,c.min[i]));bounds.max=bounds.max.map((v,i)=>Math.max(v,c.max[i]));}
 return{snapshot:{version:1,meshes,textures},components,bounds,texNames,state:state[mode]};
}
const entries=[],modelProof=[];
for(const [kind,modes,anchor] of [['scale',['idle','zeroed','reading','recorded','report','redistribute','negotiated'],[-12,1.47,-.05]],['ledger',['pending','report','redistribute','negotiated'],[0,1.47,-11.3]]]){
 for(const mode of modes){
  const id='hive_tithe_r7_'+kind+'_'+mode;
  const {snapshot,components,bounds,texNames,state}=meshScene(kind,mode);
  const sourceTriangles=snapshot.meshes.reduce((s,m)=>s+m.indices.length/3,0);
  // Full original geometry retained; no simplification while below native budget.
  const encoded=await encodeGoldSrcModel(snapshot,{animated:false,targetTriangles:Math.max(100,sourceTriangles)});
  if(encoded.stats.triangles!==sourceTriangles)throw Error('geometry lost '+id);
  const file=id+'.mdl',sha256=hash(encoded.bytes);await writeFile(join(out,file),encoded.bytes);
  entries.push({kind,mode,id,file,anchor,bytes:encoded.bytes.length,triangles:encoded.stats.triangles,sha256});
  modelProof.push({id,kind,mode,state,componentCount:components.length,sourceTriangles,boundsAuthorMetres:bounds,components,textures:texNames,encoderStats:encoded.stats,geometryDigest:hash(Buffer.concat(snapshot.meshes.flatMap(m=>[Buffer.from(m.position.buffer),Buffer.from(m.indices.buffer)])))});
  console.log(id,encoded.stats,sha256);
 }
}
await writeFile(join(out,'manifest.json'),JSON.stringify({version:1,zone:'tithe',entries},null,2)+'\n');
await writeFile(join(proof,'authored-geometry.json'),JSON.stringify({unit:'metres author X right, Y up, Z south; engine X=x*36,Y=-z*36,Z=(y-1.47)*36',source:'independent numeric geometry and original procedural typography',models:modelProof},null,2)+'\n');

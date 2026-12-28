import assert from 'node:assert/strict';
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import {NativeHiveChapter} from '../../view/hive-native-chapter.mjs';
import {campaignState,campaignAppend,availableActions,HIVE_CAMPAIGN_KEY} from '../../view/hive-campaign-state.mjs';
import {shiftCampaignState,shiftCampaignAppend,shiftCampaignAvailable,shiftCampaignDomain,SHIFT_CAMPAIGN_KEY} from '../../view/shift-campaign-domain.mjs';
import {VerdictR45Session,verdictR45Evidence,verdictR45Presentation,mountVerdictR45Folio} from '../../view/verdict-r45-folio.mjs';
import {syntheticHistories} from '../vox-r44/synthetic-fixtures.mjs';
const read=n=>JSON.parse(fs.readFileSync(new URL('../../view/'+n+'-layout.json',import.meta.url)));
const layouts={verdict:read('verdict'),epilogue:read('epilogue')};
const raw=JSON.stringify,clone=structuredClone,results={label:'Offline source-domain and simulated engine messages only; not gameplay',historical:[],synthetic:[],bridge:[],draftPermutations:0,stockPermutations:0,domChecks:0,optionalChecks:0};
const origins=syntheticHistories();
const domainFor=s=>s.source?{derive:shiftCampaignState,append:shiftCampaignAppend,options:shiftCampaignAvailable,key:SHIFT_CAMPAIGN_KEY,domain:shiftCampaignDomain}:{derive:campaignState,append:campaignAppend,options:availableActions,key:HIVE_CAMPAIGN_KEY,domain:null};
const prefix=(s,k)=>({...clone(s),history:clone(s.history.slice(0,k))});
const posLine=(x,y,z,look,ground=1)=>{const dx=look[0]-x,dz=look[2]-z,eye=y+1+28/36;const pitch=Math.atan2(eye-look[1],Math.hypot(dx,dz))*180/Math.PI;const yaw=Math.atan2(-dz,dx)*180/Math.PI;return 'HIVE_NATIVE_POSE '+[x*36,-z*36,(y+1)*36,pitch,yaw,28,ground].join(' ');};
function native(save,mode='write'){
 const d=domainFor(save),log=[],store=new Map([[d.key,raw(save)],['other','protected']]);let writes=0;
 const storage={getItem:k=>store.get(k)??null,setItem(k,v){if(mode==='fail')throw Error('offline simulated save failure');writes++;store.set(k,v);}};
 const c=new NativeHiveChapter(layouts[d.derive(save).chapter],save,{storage,...(d.domain?{domain:d.domain}:{}),presentation:verdictR45Presentation,emit:e=>log.push(e)});
 return {c,d,log,store,writes:()=>writes};
}
function open(n,target,variant='clear'){
 const {c}=n,t=c.positions[target],x=t.x,y=t.y,z=t.z+1.8;
 const where=[t.x,t.y+1.35,t.z],pose=(variant==='wrong'?posLine(x,y,z,[x,y+1.35,z+2]):variant==='far'?posLine(x,y,z+1.4,where):posLine(x,y,z,where,variant==='air'?0:1));
 assert.equal(c.observe(pose,1000),true);
 const req=c.request(1020);
 if(['wrong','far','air','locked'].includes(variant)){assert.equal(req,null);assert.equal(c.modal,null);return null;}
 assert.ok(req,target+' '+variant);assert.equal(c.pending.target.id,target);
 if(variant==='move')c.observe(posLine(x+.8,y,z,where),1030);
 if(variant==='stale')c.observe(pose,1530);
 const yes=c.observe('HIVE_NATIVE_TRACE '+req.token+' '+(variant==='occluded'?.45:1)+' 0 '+(variant==='solid'?1:0),variant==='stale'?1540:1040);
 if(variant!=='clear'){assert.equal(yes,false);assert.equal(c.modal,null);return null;}
 assert.equal(yes,true);const p=n.log.at(-1);assert.equal(p.target,target);return {p,session:new VerdictR45Session(c.state.chapter,target,c.state,p.options,p.presentation)};
}
const actions=['verdict-order','verdict-compromise','verdict-residents'];
function assertProjection(s){
 const rows=verdictR45Evidence(s);const ids=rows.map(r=>r.id),used=s.used;assert.equal(ids.includes('testimony-authority'),!!used['hear-prefect']);assert.equal(ids.includes('testimony-residents'),!!used['hear-residents']);assert.equal(ids.includes('stock'),!!used['check-stock']);assert.equal(ids.includes('mediation'),!!used['verdict-mediation']);assert.equal(ids.includes('inventory'),!!used['verdict-inventory']);
 assert.equal(ids.some(x=>x.startsWith('archive-')),!!used['review-records']);
 if(s.lineage==='shift-tithe')assert.ok(!ids.includes('archive-arrival'));
 else assert.ok(!ids.includes('archive-shift')&&!ids.includes('archive-ration')&&!ids.includes('archive-custody'));
}
function replay(label,save,where){
 const d=domainFor(save),before=raw(save);let count=0;
 for(let k=0;k<=save.history.length;k++){
  const p=prefix(save,k),s=d.derive(p);if(!layouts[s.chapter])continue;count++;assertProjection(s);
  if(s.finished){assert.deepEqual(verdictR45Presentation(s),[]);continue;}
  const n=native(p),baseline=new NativeHiveChapter(layouts[s.chapter],p,{...(d.domain?{domain:d.domain}:{})});assert.deepEqual(n.c.targets(),baseline.targets());
  const e=save.history[k];if(!e)continue;
  if(e.target==='docket'||e.target==='allocation'&&e.action==='check-stock'||e.target==='council'||e.target==='square'){
   const v=open(n,e.target);assert.ok(v&&!v.p.presentation);const {session}=v;
   if(e.action==='check-stock'){assert.equal(session.canCommit(e.action),false);assert.equal(session.commit(e.action,()=>{throw Error('wrong stock write')}),false);for(const [r,x] of [['total',120],['reserved',86],['free',34]])assert.ok(session.pickStock(r,x));}
   if(e.target==='council'){assert.equal(session.canCommit(e.action),false);for(const a of actions){assert.ok(session.choose(a));assert.equal(n.writes(),0);}if(session.draft!==e.action)assert.ok(session.choose(e.action));}
   assert.ok(session.canCommit(e.action));assert.ok(session.commit(e.action,id=>n.c.answer(id)));assert.equal(n.writes(),1);assert.equal(n.store.get('other'),'protected');assert.equal(n.store.get(d.key),raw(prefix(save,k+1)));assert.equal(raw(n.c.save),raw(prefix(save,k+1)));assert.equal(session.commit(e.action,()=>{throw Error('stale callback')}),false);
  }
  assert.equal(raw(p),raw(prefix(save,k)));
 }
 assert.equal(raw(save),before);where.push({label,prefixes:count,lineage:save.source?'shift-tithe':'legacy',outcome:d.derive(save).decisions.verdict,vox:d.derive(save).decisions.vox,exact:true});
}
for(const [name,s] of Object.entries(origins))replay(name,s,results.synthetic);
if(process.env.R45_HISTORY_DIR){
 for(const name of ['compromise','order','residents','legacy']){
 const bytes=fs.readFileSync(process.env.R45_HISTORY_DIR+'/genuine-'+name+'.json');replay(name,JSON.parse(bytes),results.historical);
 }
}
// Independent cross-product from the genuine synthetic upstream source. No fixture is ever mounted in game.
for(const [name,s] of Object.entries(origins)){
 const d=domainFor(s),k=s.history.findIndex(e=>e.action.startsWith('verdict-')&&actions.includes(e.action));assert.ok(k>0);
 const p=prefix(s,k),st=d.derive(p),opts=d.options(st,'council');
 assert.equal(opts.length,3);
 for(const id of actions){
   const next=d.append(p,{type:'choice',chapter:'verdict',target:'council',action:id});assert.ok(next);let done=next;
   for(const action of ['verdict-depart','visit-epilogue','epilogue-reaction','finish']){
    const v=d.derive(done),a=d.options(v).find(x=>x.id===action);assert.ok(a);done=d.append(done,{type:'choice',chapter:v.chapter,target:a.target,action});
   }
   replay(name+'-'+id,done,results.synthetic);
 }
 const n=native(p);const {session}=open(n,'council');const initial=raw(p),initialState=raw(st);
 for(const a of actions)for(const b of actions)for(const c of actions){assert.ok(session.reset());assert.ok(session.choose(a));assert.ok(session.choose(b));assert.ok(session.choose(c));assert.equal(n.writes(),0);assert.equal(raw(n.c.save),initial);assert.equal(raw(st),initialState);results.draftPermutations++;}
 assert.ok(session.reset());assert.equal(session.canCommit(actions[0]),false);assert.ok(session.choose(actions[0]));n.c.close();session.close();assert.equal(session.commit(actions[0],()=>{throw Error('closed draft write')}),false);assert.equal(n.writes(),0);
 for(const variant of ['wrong','far','air','occluded','solid','move','stale']){const q=native(p);open(q,'council',variant);assert.equal(q.writes(),0);results.bridge.push({name,variant,ok:true});}
 const failed=native(p,'fail'),v=open(failed,'council');assert.ok(v.session.choose(actions[0]));assert.equal(v.session.commit(actions[0],id=>failed.c.answer(id)),false);assert.equal(v.session.active,true);assert.match(v.session.notice,/Не сохранено/);assert.equal(raw(failed.c.save),raw(p));assert.equal(failed.store.get(d.key),raw(p));assert.equal(failed.writes(),0);
 const earlier=prefix(s,s.history.findIndex(e=>e.action==='check-stock')),state=d.derive(earlier);const opt=d.options(state,'allocation');
 for(const total of [34,86,120])for(const reserved of [34,86,120])for(const free of [34,86,120]){
  const t=new VerdictR45Session('verdict','allocation',state,opt);
  for(const [row,x] of [['total',total],['reserved',reserved],['free',free]])assert.ok(t.pickStock(row,x));
  assert.equal(t.stockReady(),total===120&&reserved===86&&free===34);assert.equal(t.pickStock('bad',120),false);assert.equal(t.pickStock('free',55),false);assert.ok(t.reset());assert.equal(t.stockReady(),false);results.stockPermutations++;
 }
 const pre=prefix(s,s.history.findIndex(e=>e.action==='review-records')),preState=d.derive(pre),fake=new VerdictR45Session('verdict','council',preState,optionsFake());assert.equal(fake.choose(actions[0]),false);assert.equal(fake.canCommit(actions[0]),false);assert.equal(verdictR45Evidence(preState).length,0);
 const committed=prefix(s,k+1),q=native(committed),r=open(q,'council');assert.equal(r.p.presentation,true);assert.ok(r.session.signed);assert.equal(r.session.choose(actions[0]),false);assert.equal(q.c.answer(actions[0]),false);assert.equal(q.writes(),0);assert.deepEqual(r.session.options,[]);
 // Read-only docket and completed stock must not block optional domain options.
 const docket=native(committed),arc=open(docket,'docket');assert.equal(arc.p.presentation,true);assert.equal(arc.session.has('review-records'),false);assert.equal(docket.writes(),0);
 const stock=native(committed),receipt=open(stock,'allocation');assert.ok(r45TestReceipt(receipt));assert.equal(stock.writes(),0);
 // Test read-only presentation after actual epilogue visit and exact ordinary source restores.
 const ep=prefix(s,s.history.findIndex(e=>e.action==='visit-epilogue')+1),epi=native(ep),square=open(epi,'square');assert.equal(square.p.presentation,true);assert.ok(square.session.signed);assert.equal(square.session.commit('visit-epilogue',()=>{throw Error('revisit write')}),false);assert.equal(epi.writes(),0);assert.equal(epi.store.get(d.key),raw(ep));
 if(d.options(d.derive(committed),'allocation').some(a=>a.id==='verdict-inventory')){assert.equal(receipt.p.presentation,undefined);assert.equal(receipt.session.has('verdict-inventory'),true);results.optionalChecks++;}
}
function optionsFake(){return actions.map(id=>({id,label:id}));}
function r45TestReceipt(r){return !r.session.has('check-stock')&&r.session.state.used['check-stock'];}
// Test all optional evidence flags from genuine domain-authorized optional actions with trained persona if available.
for(const [name,s] of Object.entries(origins)){
 const d=domainFor(s),k=s.history.findIndex(e=>e.action.startsWith('verdict-')&&actions.includes(e.action));let p=prefix(s,k);
 for(const id of ['verdict-mediation','verdict-inventory']){
  let st=d.derive(p),a=d.options(st).find(a=>a.id===id);
  if(!a&&st.player.persona){const skill=id==='verdict-mediation'?'communication':'observation',trained=d.append(p,{type:'train',skill});if(trained){p=trained;st=d.derive(p);a=d.options(st).find(a=>a.id===id);}}
  if(!a)continue;const q=d.append(p,{type:'choice',chapter:'verdict',target:a.target,action:id});assert.ok(q);assert.ok(!verdictR45Evidence(st).some(r=>r.id===(id==='verdict-mediation'?'mediation':'inventory')));assert.ok(verdictR45Evidence(d.derive(q)).some(r=>r.id===(id==='verdict-mediation'?'mediation':'inventory')));p=q;results.optionalChecks++;
 }
}
assert.ok(results.optionalChecks>=2);
// Minimal DOM test doubles exercise original mount/button event handlers, not visual layout.
class Node {
 constructor(tag){this.tagName=tag;this.children=[];this.attributes={};this.handlers={};this.disabled=false;this.textContent='';this.className='';this.classList={add:x=>this.className+=' '+x};}
 append(...nodes){this.children.push(...nodes);}
 setAttribute(k,v){this.attributes[k]=String(v);}
 addEventListener(k,f){this.handlers[k]=f;}
 focus(){globalThis.document.activeElement=this;}
 querySelector(q){return this.all().find(n=>n.tagName==='button'&&!n.disabled)??null;}
 all(){return [this,...this.children.flatMap(n=>n.all())];}
 click(){if(!this.disabled)this.handlers.click?.();}
}
globalThis.document={createElement:t=>new Node(t),activeElement:null};
const name=n=>[n.textContent,...n.children.map(name)].join(' ');
for(const [label,s] of Object.entries(origins)){
 const d=domainFor(s),k=s.history.findIndex(e=>actions.includes(e.action)),p=prefix(s,k),state=d.derive(p),session=new VerdictR45Session('verdict','council',state,d.options(state,'council'));
 const host=new Node('div');let writes=0;assert.ok(mountVerdictR45Folio(host,session,{answer:()=>{writes++;return true},optional:()=>{},close:new Node('button')}));
 const all=host.all(),buttons=all.filter(n=>n.tagName==='button'),drafts=buttons.filter(n=>n.className.includes('r45-order')),sign=buttons.find(n=>n.textContent==='Подписать выбранный наряд');assert.equal(drafts.length,3);assert.ok(sign.disabled);assert.ok(document.activeElement);
 drafts[0].click();assert.equal(sign.disabled,false);assert.equal(writes,0);drafts[1].click();assert.equal(writes,0);assert.equal(drafts[0].attributes['aria-pressed'],'false');assert.equal(drafts[1].attributes['aria-pressed'],'true');assert.match(name(host),/МАТЕРИАЛЫ ДЕЛА/);
 sign.click();sign.click();assert.equal(writes,1);assert.equal(session.active,false);results.domChecks++;
}
for(const [label,s] of Object.entries(origins)){
 const d=domainFor(s),k=s.history.findIndex(e=>e.action==='check-stock'),p=prefix(s,k),st=d.derive(p),session=new VerdictR45Session('verdict','allocation',st,d.options(st,'allocation'));
 let writes=0;const host=new Node('div');mountVerdictR45Folio(host,session,{answer:()=>{writes++;return true},optional:()=>{},close:new Node('button')});
 const groups=host.all().filter(n=>n.attributes.role==='group'),confirm=host.all().find(n=>n.textContent==='Сверить и зарегистрировать'),reset=host.all().find(n=>n.textContent==='Очистить ведомость');
 assert.equal(groups.length,3);groups[0].children.find(n=>n.textContent==='34').click();confirm.click();assert.equal(writes,0);assert.match(name(host),/Строки не сходятся/);reset.click();assert.equal(writes,0);
 ['120','86','34'].forEach((v,i)=>groups[i].children.find(n=>n.textContent===v).click());confirm.click();confirm.click();assert.equal(writes,1);results.domChecks++;
 const done=prefix(s,s.history.findIndex(e=>actions.includes(e.action))+1),signed=new VerdictR45Session('verdict','council',d.derive(done),[],true),sh=new Node('div');
 mountVerdictR45Folio(sh,signed,{answer:()=>{throw Error('readonly signed write')},optional:()=>{},close:new Node('button')});assert.match(name(sh),/НАРЯД ПОДПИСАН/);assert.ok(!sh.all().some(n=>n.tagName==='button'));results.domChecks++;
 const dr=prefix(s,s.history.findIndex(e=>e.action==='review-records')),ds=new VerdictR45Session('verdict','docket',d.derive(dr),d.options(d.derive(dr),'docket')),dh=new Node('div');
 let review=0;mountVerdictR45Folio(dh,ds,{answer:()=>{review++;return true},optional:()=>{},close:new Node('button')});assert.match(name(dh),/Показание ещё не записано/);assert.match(name(dh),/Ведомость ещё не сверена/);dh.all().find(n=>n.textContent==='Изучить дело · внести запись').click();assert.equal(review,1);results.domChecks++;
 const ep=prefix(s,s.history.findIndex(e=>e.action==='visit-epilogue')),es=new VerdictR45Session('epilogue','square',d.derive(ep),d.options(d.derive(ep),'square')),eh=new Node('div');
 let visit=0;mountVerdictR45Folio(eh,es,{answer:()=>{visit++;return true},optional:()=>{},close:new Node('button')});assert.match(name(eh),/НАРЯД ПОДПИСАН/);eh.all().find(n=>n.textContent==='Осмотреть изменившийся район').click();assert.equal(visit,1);results.domChecks++;
}
console.log(JSON.stringify(results,null,2));

// Deterministic local-state and accessible control unit tests. No browser or user saves.
import {strict as A} from 'node:assert';
import {cycleMenuFocus} from './arrival-input.mjs';
import {VoxR40Session,voxR40Goal,voxR40Presentation,voxR40Evidence,mountVoxR40Console,mountVoxR40Archive} from './vox-r40-console.mjs';
const base={chapter:'vox',used:{'open-vox':true,'diagnose-vox':true,'take-module':true,'repair-vox':true},progress:{items:{fuse:1}},decisions:{},finished:false};
const stateFor=kind=>{let s=structuredClone(base);for(let n of ({diag:['diagnose-vox','take-module','repair-vox'],repair:['repair-vox'],relay:[]}[kind]))delete s.used[n];return s;};
const make=k=>new VoxR40Session({diag:'diagnose-vox',repair:'repair-vox',relay:'check-signal'}[k],stateFor(k));
let checks=0,commits=0;
function ck(fn){fn();checks++;}
const commit=()=>{commits++;return true;};
ck(()=>{A.throws(()=>new VoxR40Session('unknown',base));A.throws(()=>new VoxR40Session('repair-vox',{...stateFor('repair'),progress:{items:{fuse:0}}}));A.throws(()=>new VoxR40Session('diagnose-vox',{...base}));A.throws(()=>new VoxR40Session('check-signal',{...stateFor('relay'),chapter:'verdict'}));});
for (const order of [['power','stability','link'],['link','stability','power'],['stability','power','link'],['power','link','stability'],['link','power','stability'],['stability','link','power']])ck(()=>{
 const s=make('diag');s.chooseFault('power');A.equal(s.verify(),false);A.equal(s.confirm(commit),false);
 for(const id of order){A(s.inspect(id));A.equal(s.confirm(commit),false);}
 for(const wrong of ['antenna','ledger']){A(s.chooseFault(wrong));A.equal(s.verify(),false);A.equal(s.confirm(commit),false);}
 A(s.chooseFault('power'));A(s.verify());let n=commits;A(s.confirm(commit));A.equal(commits,n+1);A.equal(s.confirm(commit),false);A.equal(s.reset(),false);A.equal(s.inspect('power'),false);
});
for (const order of [['power','stability','link'],['link','stability','power'],['stability','power','link'],['power','link','stability'],['link','power','stability'],['stability','link','power']])ck(()=>{
 const s=make('repair');for(const id of order)s.operate(id);A.equal(s.ready,order.join()==='power,stability,link');const n=commits;if(s.ready){A.equal(s.confirm(()=>false),false);A(s.ready);A(s.confirm(commit));A.equal(commits,n+1);}else{A.equal(s.confirm(commit),false);A.equal(commits,n);A(s.reset());A.equal(s.steps,0);A.equal(s.ready,false);}
});
for(const sector of ['IV','VII','IX'])for(const code of [17,24,31])ck(()=>{const s=make('relay');A(s.selectSector(sector));A(s.selectCode(code));A.equal(s.verify(),false);A(s.inspect('packet'));A.equal(s.verify(),sector==='VII'&&code===24);const n=commits;if(s.ready){A(s.confirm(commit));A.equal(commits,n+1);}else{A.equal(s.confirm(commit),false);A.equal(commits,n);}});
for(const k of ['diag','repair','relay'])ck(()=>{const s=make(k);const n=commits;s.close();A.equal(s.reset(),false);A.equal(s.inspect('power'),false);A.equal(s.operate('power'),false);A.equal(s.selectSector('VII'),false);A.equal(s.chooseFault('power'),false);A.equal(s.confirm(commit),false);A.equal(commits,n);});
ck(()=>{const s=make('repair');s.operate('power');s.operate('stability');s.operate('link');A(s.ready);A(s.reset());A.equal(s.ready,false);A.equal(s.steps,0);A.equal(s.operate('unknown'),false);});
ck(()=>{const s=make('diag');A.equal(s.inspect('unknown'),false);A.equal(s.chooseFault('unknown'),false);const r=make('relay');A.equal(r.selectSector('III'),false);A.equal(r.selectCode('24'),false);});
ck(()=>{let s=stateFor('repair');A.equal(voxR40Presentation(s).map(x=>x.id).join(),'diagnostic');A(voxR40Goal(s).includes('распределителя'));A.equal(voxR40Evidence(s).length,1);s.used['repair-vox']=true;A.deepEqual(voxR40Presentation(s).map(x=>x.id),['diagnostic','distribution']);A(voxR40Goal(s).includes('ретранслятор'));s.used['check-signal']=true;A.deepEqual(voxR40Presentation(s).map(x=>x.id),['diagnostic','distribution','relay']);A.equal(voxR40Evidence(s).length,3);s.chapter='verdict';A.deepEqual(voxR40Presentation(s),[]);});
// Minimal DOM harness proves deterministic UI controls, accessible labels/focus,
// no commit without explicit final control. Does not render CSS or native game.
class N{
 constructor(tag){this.tagName=tag;this.children=[];this.dataset={};this.style={};this.attrs={};this.listeners={};this.disabled=false;this.textContent='';this.tabIndex=tag==='button'?0:-1;}
 append(...n){this.children.push(...n);}
 replaceChildren(...n){this.children=n;}
 setAttribute(k,v){this.attrs[k]=v;}
 addEventListener(k,f){this.listeners[k]=f;}
 focus(){globalThis.focused=this;}
 scrollIntoView(){globalThis.scrolled=this;}
 querySelectorAll(){return this.children.flatMap(n=>[n,...n.querySelectorAll()]).filter(n=>n.tagName==='button'&&!n.disabled);}
 closest(){return null;}
 getClientRects(){return [{}];}
 click(){if(!this.disabled)this.listeners.click?.();}
}
globalThis.document={createElement:n=>new N(n),get activeElement(){return globalThis.focused;}};
const walk=n=>[n,...n.children.flatMap(walk)],get=(r,k)=>walk(r).find(n=>n.dataset.voxControl===k),click=(r,k)=>{const n=get(r,k);A(n,k);n.click();};
for(const kind of ['diag','repair','relay'])ck(()=>{
 const root=new N('div'),s=make(kind),n=commits;mountVoxR40Console(root,s,{commit});A(get(root,'confirm').disabled);A(walk(root).some(x=>x.attrs.role==='status'));A.equal(commits,n);A(globalThis.focused.dataset.voxControl);A.equal(globalThis.focused,globalThis.scrolled);
 const panel=new N('div'),close=new N('button');panel.append(root,close);let first=globalThis.focused;
 A(cycleMenuFocus(panel,true));A.equal(globalThis.focused,close);A(cycleMenuFocus(panel,false));A.equal(globalThis.focused,first);
 const enabled=panel.querySelectorAll();for(let i=0;i<enabled.length;i++){A(cycleMenuFocus(panel,false));A(!globalThis.focused.disabled);}A.equal(globalThis.focused,first);
 if(kind==='diag'){click(root,'fault-power');A.equal(globalThis.focused.dataset.voxControl,'fault-power');A.equal(globalThis.focused,globalThis.scrolled);click(root,'verify');A(get(root,'confirm').disabled);for(const id of ['power','stability','link'])click(root,'inspect-'+id);click(root,'fault-antenna');click(root,'verify');A(get(root,'confirm').disabled);click(root,'fault-power');click(root,'verify');}
 if(kind==='repair'){click(root,'operate-link');A.equal(s.steps,0);click(root,'operate-power');click(root,'reset');A.equal(s.steps,0);for(const id of ['power','stability','link'])click(root,'operate-'+id);}
 if(kind==='relay'){click(root,'sector-VII');click(root,'code-24');click(root,'verify');A(get(root,'confirm').disabled);click(root,'inspect-packet');click(root,'verify');}
 A(!get(root,'confirm').disabled);const old=get(root,'confirm');click(root,'confirm');A.equal(commits,n+1);old.click();A.equal(commits,n+1);A(s.closed);
});
ck(()=>{let root=new N('div'),st={...base,used:{...base.used,'check-signal':true}};A(mountVoxR40Archive(root,'relay',st));A.equal(walk(root).filter(n=>n.tagName==='button').length,0);A(walk(root).some(x=>x.textContent.includes('VII-24')));});
console.log(JSON.stringify({status:'pass',sessionAndDOMChecks:checks,localCommitCallbacks:commits,mockKeyboardFocusCycles:3}));

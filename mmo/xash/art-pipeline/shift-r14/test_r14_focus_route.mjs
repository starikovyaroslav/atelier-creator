import {readFile} from 'node:fs/promises';import assert from 'node:assert/strict';import vm from 'node:vm';
const root=process.argv[2]||'work/source/mmo/xash/view';
const src=await readFile(root+'/shift-vii-runtime.mjs','utf8'),loader=await readFile(root+'/loader.mjs','utf8');
const fn=src.slice(src.indexOf(' function cycleInteractionTab(e)'),src.indexOf(' chapter=new NativeHiveChapter'));
assert(fn.includes('function cycleInteractionTab')&&src.indexOf('if(cycleInteractionTab(e))return true;')<src.indexOf("if(modal&&e.target?.closest?.('button,input"));
assert(loader.indexOf('if(storyRuntime?.handleKey(e))')<loader.indexOf("if(event.target instanceof HTMLElement&&event.target.closest('button,input,a,summary,select,textarea')"));
const controls=Array.from({length:3},(_,i)=>({name:i,hidden:false,tabIndex:0,getClientRects:()=>[{}],focus(){doc.activeElement=this}})),doc={activeElement:controls[0]},dialog={open:true,matches:()=>true,querySelectorAll:()=>controls};
const context=vm.createContext({dialog,document:doc});vm.runInContext(fn,context);
const cycle=shiftKey=>vm.runInContext('cycleInteractionTab({code:"Tab",shiftKey:'+shiftKey+'})',context);
for(const i of [1,2,0,1,2,0]){assert(cycle(false));assert.equal(doc.activeElement.name,i)}
for(const i of [2,1,0,2,1,0]){assert(cycle(true));assert.equal(doc.activeElement.name,i)}
doc.activeElement={};assert(cycle(false));assert.equal(doc.activeElement.name,0);doc.activeElement={};assert(cycle(true));assert.equal(doc.activeElement.name,2);
assert.equal(vm.runInContext('cycleInteractionTab({code:"Enter"})',context),false);assert.equal(vm.runInContext('cycleInteractionTab({code:"Escape"})',context),false);
dialog.open=false;assert.equal(cycle(false),false);dialog.open=true;dialog.matches=()=>false;assert.equal(cycle(false),false);
console.log('PASS scoped focus cycle both directions, recovered external activeElement, other keys/closed/other dialog untouched, exact loader interception order');

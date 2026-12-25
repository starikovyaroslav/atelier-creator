import {test} from 'node:test';
import assert from 'node:assert/strict';
import {newLegacyArrakis as newArrakis,arrakisState,arrakisAppend,arrakisOptions,readArrakis,writeArrakis,ARRAKIS_KEY} from './view/arrakis-state.mjs';
const take=(s,target,action)=>{const next=arrakisAppend(s,{type:'choice',target,action});assert(next,action);return next;};
test('all four independent desert routes/decisions have a finish and bounded resources',()=>{
 for(const route of ['route-shade','route-short'])for(const decision of ['water-community','water-expedition']){
  let s=newArrakis();s=take(s,'water','take-water');s=take(s,'guide','hear-guide');s=take(s,'shelter',route);s=take(s,'lookout','observe-worm');
  assert.equal(arrakisOptions(arrakisState(s),'station').length,0);s=arrakisAppend(s,{type:'scene-complete',id:'shai-hulud',mode:route==='route-short'?'skip':'complete'});assert(s);
  assert.equal(arrakisAppend(s,{type:'scene-complete',id:'shai-hulud',mode:'complete'}),null);
  s=take(s,'station',decision);s=take(s,'exit','finish');assert(arrakisState(s).finished);assert(arrakisState(s).water>=0);assert.equal(arrakisOptions(arrakisState(s)).length,0);
 }
});
test('separate save key, forged or repeated actions rejected and storage errors do not overwrite',()=>{
 const store=new Map([['hive.production.v1','untouched']]),storage={getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)};
 assert(writeArrakis(storage,newArrakis()));assert.equal(store.get('hive.production.v1'),'untouched');assert.equal(readArrakis(storage).status,'ready');assert.equal(arrakisAppend(newArrakis(),{type:'choice',target:'exit',action:'finish'}),null);
 assert.throws(()=>arrakisState({version:1,worldId:'hive',history:[]}));assert.equal(writeArrakis({setItem(){throw Error('quota');}},newArrakis()),false);
 assert(store.has(ARRAKIS_KEY));
});

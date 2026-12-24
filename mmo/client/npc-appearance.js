/** Author-edited Atelier presets, one fully fitted ensemble per NPC. The
 *  game's ordinary gameAppearance validator produces each full state. */
export const NPC_APPEARANCES=Object.freeze({
 prefect:Object.freeze({
   bodyType:'male',head:'human',height:181,weight:8,muscle:26,shoulders:28,chest:-30,waist:-7,hips:-27,
   headWidth:24,headHeight:12,jaw:30,chin:24,cheeks:28,cheekHollow:30,
   noseLength:30,noseBridge:29,eyeSize:-17,eyeTilt:-14,browHeight:-22,lips:-28,smile:-28,
   skin:'#eed7c1',eyes:'#b4b8b1',hair:'#ede8dc',hairstyle:'short01',
   top:'maleFormalTop',bottom:'maleFormalBottom',footwear:'boots',
   topColor:'#657075',bottomColor:'#657075',footwearColor:'#657075'
 }),
 merchant:Object.freeze({
   head:'human',height:164,weight:30,muscle:8,shoulders:-8,chest:18,waist:22,hips:30,
   headWidth:5,headFat:18,headHeight:-16,cheeks:29,jaw:-12,chinProjection:20,
   noseWidth:12,noseDepth:20,noseTip:25,eyeSize:20,browTilt:12,lips:28,smile:22,
   skin:'#ba9b77',eyes:'#d4b66b',hair:'#d08a4c',hairstyle:'bob01',
   top:'classicTop',bottom:'casualBottom',footwear:'leatherShoes',
   topColor:'#ae696b',bottomColor:'#82977a',footwearColor:'#657075'
 }),
 guard:Object.freeze({
   bodyType:'male',head:'human',height:183,weight:12,muscle:30,shoulders:30,chest:-30,waist:-14,hips:-22,
   headWidth:18,headHeight:10,jaw:30,chin:30,cheeks:17,noseWidth:24,noseDepth:9,
   eyeSize:-15,eyeDistance:-10,browHeight:-27,lips:-24,smile:-22,
   skin:'#997354',eyes:'#9c7551',hair:'#363331',hairstyle:'short01',
   tattoo:'stripes',tattooPlace:'face',tattooSize:65,tattooOpacity:72,tattooColor:'#17201e',
   top:'maleCoatTop',bottom:'maleCoatBottom',footwear:'boots',
   topColor:'#657075',bottomColor:'#82977a',footwearColor:'#657075'
 }),
 enginseer:Object.freeze({
   bodyType:'male',head:'robot',height:176,weight:-27,muscle:-9,shoulders:13,chest:-30,waist:-23,hips:-23,
   skin:'#ba9b77',hairstyle:'none',robotShape:'angular',robotEyes:'round',robotEars:'rings',
   robotMouth:'grille',metal:'#323e42',glow:'#ff7d6e',metalType:'brushed',
   top:'maleCoatTop',bottom:'maleCoatBottom',footwear:'boots',
   topColor:'#ae696b',bottomColor:'#657075',footwearColor:'#657075'
 }),
 felinid:Object.freeze({
   head:'felinid',bodyType:'female',height:166,weight:-12,muscle:18,shoulders:-9,hips:5,
   headWidth:-12,cheeks:20,jaw:-12,noseWidth:-12,noseTip:15,eyeSize:17,eyeTilt:20,
   felineEarType:'pointed',felineEars:88,felineMuzzle:18,tailLength:112,
   skin:'#dbb18c',eyes:'#d4b66b',hair:'#d08a4c',hairstyle:'short04',
   top:'casualTop',bottom:'casualBottom',footwear:'boots',kit:'merchant',
   topColor:'#82977a',bottomColor:'#657075',footwearColor:'#657075'
 }),
 'arrakis-guide':Object.freeze({bodyType:'male',head:'human',height:177,weight:-8,muscle:18,shoulders:18,skin:'#aa7956',eyes:'#72adb7',hair:'#332a22',hairstyle:'short01',top:'maleCoatTop',bottom:'maleCoatBottom',footwear:'boots',kit:'desert',topColor:'#8a7250',bottomColor:'#6b6251',footwearColor:'#39332c'}),
 'arrakis-waterkeeper':Object.freeze({bodyType:'female',head:'human',height:169,weight:2,muscle:8,skin:'#b38663',eyes:'#75a7b2',hair:'#32291f',hairstyle:'bob01',top:'classicTop',bottom:'casualBottom',footwear:'boots',kit:'desert',topColor:'#c2a378',bottomColor:'#8c7862',footwearColor:'#40372b'}),
 'arrakis-surveyor':Object.freeze({bodyType:'male',head:'human',height:183,weight:-13,muscle:12,skin:'#bba187',eyes:'#7eaaae',hair:'#41382f',hairstyle:'short01',top:'maleCoatTop',bottom:'maleCoatBottom',footwear:'boots',kit:'desert',topColor:'#66716a',bottomColor:'#857258',footwearColor:'#453d33'}),
 // Original Shift VII art-pass cast. Distinct faces, ages, proportions and
 // role palettes; costumes are fitted from the existing authored kits.
 'shift-clerk':Object.freeze({bodyType:'male',head:'human',height:182,weight:-9,muscle:9,shoulders:18,waist:-20,headWidth:8,jaw:21,cheeks:-16,noseLength:21,eyeSize:-12,browHeight:-16,skin:'#d0b49a',eyes:'#a0a9a1',hair:'#adac9a',hairstyle:'short01',top:'maleFormalTop',bottom:'maleFormalBottom',footwear:'boots',kit:'prefect',topColor:'#414c4c',bottomColor:'#384346',footwearColor:'#262b2d'}),
 'shift-ivo':Object.freeze({bodyType:'male',head:'human',height:171,weight:-16,muscle:19,shoulders:17,waist:-13,headWidth:-10,jaw:23,cheekHollow:28,noseWidth:23,eyeSize:-13,browTilt:-19,skin:'#9c7459',eyes:'#80634c',hair:'#302a24',hairstyle:'short01',top:'maleCoatTop',bottom:'maleCoatBottom',footwear:'boots',kit:'worker',topColor:'#706b4f',bottomColor:'#444a45',footwearColor:'#343631'}),
 'shift-witness':Object.freeze({bodyType:'male',head:'human',height:167,weight:5,muscle:-10,shoulders:-12,waist:8,headWidth:16,headHeight:-6,jaw:-17,chinProjection:5,noseLength:16,eyeSize:2,skin:'#b18c71',eyes:'#746b53',hair:'#887e70',hairstyle:'short04',top:'maleCoatTop',bottom:'maleCoatBottom',footwear:'boots',kit:'merchant',topColor:'#544a42',bottomColor:'#55554a',footwearColor:'#303130'}),
 'shift-rem':Object.freeze({bodyType:'male',head:'robot',height:178,weight:-19,muscle:3,shoulders:13,waist:-21,skin:'#b99372',hairstyle:'none',robotShape:'angular',robotEyes:'round',robotEars:'rings',robotMouth:'grille',metal:'#4f6366',glow:'#dba36d',metalType:'brushed',top:'maleCoatTop',bottom:'maleCoatBottom',footwear:'boots',kit:'enginseer',topColor:'#663d35',bottomColor:'#354446',footwearColor:'#252b2a'}),
 'shift-guard':Object.freeze({bodyType:'male',head:'human',height:188,weight:17,muscle:30,shoulders:30,chest:8,waist:-12,headWidth:21,jaw:30,noseWidth:20,eyeSize:-16,browHeight:-22,skin:'#805b45',eyes:'#736b52',hair:'#201d19',hairstyle:'short01',top:'maleCoatTop',bottom:'maleCoatBottom',footwear:'boots',kit:'guard',topColor:'#303c3b',bottomColor:'#384641',footwearColor:'#202826'}),
 'shift-resident':Object.freeze({bodyType:'female',head:'human',height:165,weight:-5,muscle:8,shoulders:-12,hips:12,headWidth:-8,eyeSize:10,cheeks:20,noseLength:12,lips:0,skin:'#bf9f80',eyes:'#8b9d8d',hair:'#3d3930',hairstyle:'bob02',top:'casualTop',bottom:'casualBottom',footwear:'boots',kit:'worker',topColor:'#5f6961',bottomColor:'#4e5150',footwearColor:'#373a36'}),
 'shift-ration':Object.freeze({bodyType:'female',head:'human',height:173,weight:22,muscle:13,shoulders:9,waist:12,headWidth:16,headFat:15,jaw:10,cheeks:18,noseWidth:14,eyeSize:-2,skin:'#b39170',eyes:'#88734c',hair:'#57483c',hairstyle:'bob01',top:'classicTop',bottom:'casualBottom',footwear:'leatherShoes',kit:'merchant',topColor:'#877055',bottomColor:'#43534d',footwearColor:'#302c29'}),
 worker:Object.freeze({
   bodyType:'male',head:'human',height:169,weight:20,muscle:30,shoulders:26,chest:-27,waist:13,hips:-15,
   headWidth:-11,headHeight:-14,jaw:22,chinProjection:8,cheekHollow:30,foreheadSlope:-21,
   noseLength:-11,noseWidth:26,noseTip:-13,eyeSize:-12,eyeHeight:-10,browTilt:-15,lips:-10,smile:-12,
   skin:'#64432f',eyes:'#9c7551',hair:'#363331',hairstyle:'short01',
   top:'maleCoatTop',bottom:'maleCoatBottom',footwear:'boots',
   topColor:'#82977a',bottomColor:'#657075',footwearColor:'#657075'
 })
});
export function npcAppearance(style,normalize){
 if(typeof normalize!=='function')throw new Error('NPCs require the Atelier appearance validator');
 const preset=NPC_APPEARANCES[style]||NPC_APPEARANCES.worker;
 const result=normalize({...preset,kit:preset.kit||(Object.hasOwn(NPC_APPEARANCES,style)?style:'worker')});
 // This fixed author-owned palette is not user input. The editor validator
 // intentionally only accepts public swatches; preserve exact canonical
 // role colors after validating every other field, without loosening the
 // user's appearance input validation.
 for(const key of ['skin','eyes','hair','topColor','bottomColor','footwearColor','metal','glow','tattooColor'])if(/^#[a-f0-9]{6}$/i.test(preset[key]||''))result[key]=preset[key];
 // Clothing is mandatory for these particular NPCs, even when player clothing
 // is optional. Reject rather than rendering an unintended undressed model.
 if(result.top==='none'||result.bottom==='none'||result.footwear==='none')throw new Error('Invalid NPC wardrobe preset');
 return result;
}

/** One asynchronous CharacterScene load at a time, nearest pending first.
 * start(record) returns an idempotent disposable handle {ready,dispose}.
 * A reset during a load invalidates its generation and immediately disposes
 * the handle; the old promise still owns the single slot until it settles. */
export class NPCLoadQueue{
 constructor({start,onReady=()=>{},onError=()=>{},clock=()=>performance.now(),loadRadius=36}){
   this.start=start;this.onReady=onReady;this.onError=onError;this.clock=clock;this.loadRadius=loadRadius;
   this.records=[];this.generation=0;this.active=null;this.position={x:0,z:8};
 }
 replace(records){
   this.reset();
   this.records=records;
   for(const n of records)Object.assign(n,{loadStatus:'queued',tries:0,retryAt:0,handle:null});
 }
 update(position){
   if(position)this.position={x:position.x,z:position.z};
   if(this.active)return;
   const now=this.clock(),p=this.position;
   const candidates=this.records.filter(n=>Math.hypot(n.x-p.x,n.z-p.z)<=this.loadRadius&&(n.loadStatus==='queued'||n.loadStatus==='retry'&&now>=n.retryAt));
   candidates.sort((a,b)=>Math.hypot(a.x-p.x,a.z-p.z)-Math.hypot(b.x-p.x,b.z-p.z));
   const n=candidates[0];if(!n)return;
   const generation=this.generation;
   n.loadStatus='loading';n.tries++;
   const promise=(async()=>{
     try{
       const handle=this.start(n);
       n.handle=handle;
       await handle.ready;
       if(this.generation!==generation){handle.dispose();return}
       n.loadStatus='ready';this.onReady(n,handle);
     }catch(error){
       n.handle?.dispose();n.handle=null;
       if(this.generation!==generation)return;
       n.loadStatus=n.tries<2?'retry':'failed';n.retryAt=this.clock()+2400;
       this.onError(n,error);
     }
   })();
   this.active=promise;
   promise.finally(()=>{if(this.active===promise)this.active=null});
 }
 reset(){
   this.generation++;
   for(const n of this.records)n.handle?.dispose();
   this.records=[];
   // Do not clear active here: a stale in-flight request must finish first.
 }
}

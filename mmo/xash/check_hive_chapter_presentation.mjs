import {test} from 'node:test';
import assert from 'node:assert/strict';
import {CHAPTER_INTROS,chapterSceneSample} from './view/hive-chapter-scenes.mjs';
import {NATIVE_HIVE_LAYOUTS} from './view/hive-chapter-launch.mjs';
import {chapterActor} from './view/hive-chapter-ambient.mjs';
import {chapterDialogue,CHAPTER_CHALLENGES} from './view/hive-dialog-content.mjs';
test('intro camera samples remain in authored map bounds and finish without state change',()=>{
 for(const [id,s] of Object.entries(CHAPTER_INTROS)){
  const l=NATIVE_HIVE_LAYOUTS[id],duration=s.shots.at(-1).at;
  for(let t=0;t<duration;t+=100){const frame=chapterSceneSample(s,t),[x,z,y,pitch,yaw]=frame.view;assert.equal(frame.done,false);assert(x/36>=l.bounds.x[0]&&x/36<=l.bounds.x[1]);assert(-z/36>=l.bounds.z[0]&&-z/36<=l.bounds.z[1]);assert(y/36>=l.bounds.y[0]&&y/36<=l.bounds.y[1]);assert(Math.abs(pitch)<89&&Math.abs(yaw)<=180);}
  assert.equal(chapterSceneSample(s,duration).done,true);
 }
});
test('ambient resident walks at authored rate while interaction anchors remain stable',()=>{
 const a=chapterActor('tithe','shift-worker',[-7.5,0,-5,0],0,{}),b=chapterActor('tithe','shift-worker',[-7.5,0,-5,0],1,{});
 assert.equal(a.sequence,1);assert(Math.abs(Math.hypot(b.x-a.x,b.z-a.z)-.92)<.001);
 const c=chapterActor('tithe','mara',[-10,0,9,0],100,{});assert.equal(c.x,-10);assert.equal(c.z,9);
});
test('every evidence challenge has a single valid authored answer; endings visibly differ in dialogue',()=>{
 for(const steps of Object.values(CHAPTER_CHALLENGES))for(const s of steps){assert(s.options[s.correct]);assert.equal(new Set(s.options).size,s.options.length);}
 const outcomes=['order','compromise','residents'].map(verdict=>chapterDialogue('epilogue','square',{decisions:{verdict}}).text);
 assert.equal(new Set(outcomes).size,3);
});

import assert from 'node:assert/strict';
import {HiveSession} from './view/session.mjs';
const url=process.env.HIVE_WS_URL??'ws://127.0.0.1:8766/ws';
const observed=[[],[]],status=[[],[]];
const clients=[0,1].map(i=>new HiveSession({url,onPacket:p=>observed[i].push(p),onStatus:s=>status[i].push(s)}));
const wait=async(predicate)=>{const end=Date.now()+5000;while(Date.now()<end){if(predicate())return;await new Promise(r=>setTimeout(r,25));}throw Error('Timeout');};
try{
 clients[0].join({name:'Xash A',appearance:{head:'human',bodyType:'male'}});
 await wait(()=>clients[0].me);
 clients[1].join({name:'Xash B',appearance:{head:'felinid',bodyType:'female'}});
 await wait(()=>clients.every(c=>c.players.size===2&&c.me));
 assert.equal(clients[0].players.get(clients[1].id).appearance.head,'felinid');
 assert.equal(clients[1].players.get(clients[0].id).appearance.bodyType,'male');
 const start=clients[0].players.get(clients[1].id).x;
 clients[1].move(1,0);
 await wait(()=>clients[0].players.get(clients[1].id).x>start);
 clients[1].move(0,0);
 assert.equal(clients[0].players.get(clients[1].id).appearance.head,'felinid');
 clients[0].send({type:'npc',id:'prefect'});await wait(()=>observed[0].some(p=>p.type==='npc-dialogue'&&p.ok));
 clients[0].move(0,-1);await wait(()=>clients[0].me.z<7.3);clients[0].move(0,0);
 clients[0].send({type:'quest',target:'contract-1:1'});await wait(()=>clients[0].target?.id==='contract-1:2');
 clients[0].send({type:'chat',text:'Hive transport verification'});await wait(()=>observed[1].some(p=>p.type==='chat'&&p.text==='Hive transport verification'));
 clients[1].close();await wait(()=>clients[0].players.size===1);
 assert.equal(clients[0].players.get(clients[0].id).appearance.bodyType,'male');
 console.log('PASS: original backend, two independent transport clients, appearance cache, movement, NPC, first quest, chat, disconnect');
}finally{clients.forEach(c=>c.close());}

// A transport to the original authoritative Hive server. Rendering is separate;
// no quest, reward, collision or dialogue rules are duplicated in this client.
export function hiveSocketUrl(locationLike=location){
 return (locationLike.protocol==='https:'?'wss:':'ws:')+'//'+locationLike.host+'/ws';
}
export class HiveSession {
 constructor({url=hiveSocketUrl(),WebSocketImpl=WebSocket,onPacket=()=>{},onStatus=()=>{}}={}){
  this.url=url;this.WebSocketImpl=WebSocketImpl;this.onPacket=onPacket;this.onStatus=onStatus;
  this.socket=null;this.id=null;this.players=new Map();this.npcs=[];this.target=null;
 }
 join({name,appearance,accessCode='',color='amber',resume=false,applyAppearance=false}){
  if(this.socket&&this.socket.readyState<2)throw Error('Соединение уже открыто');
  this.players.clear();this.npcs=[];this.target=null;this.id=null;
  const socket=new this.WebSocketImpl(this.url);this.socket=socket;this.onStatus('connecting');
  socket.addEventListener('open',()=>socket.send(JSON.stringify({type:'join',name,appearance,accessCode,color,...(resume?{resume:true,...(applyAppearance?{applyAppearance:true}:{})}:{})})));
  socket.addEventListener('message',event=>{
   if(this.socket!==socket)return;
   let packet;try{packet=JSON.parse(event.data);}catch{return;}
   if(packet.type==='welcome'){this.id=packet.id;this.onStatus('connected');}
   if(packet.type==='denied'){this.onStatus('denied',packet.message);socket.close();}
   if(packet.type==='state'&&Array.isArray(packet.players)){
    const active=new Set(packet.players.map(p=>p.id));
    for(const id of this.players.keys())if(!active.has(id))this.players.delete(id);
    for(const player of packet.players){const old=this.players.get(player.id);this.players.set(player.id,{...old,...player,appearance:player.appearance??old?.appearance});}
   }
   if(packet.type==='npcs'&&Array.isArray(packet.npcs))this.npcs=packet.npcs;
   if(packet.type==='quest')this.target=packet.target;
   this.onPacket(packet,this);
  });
  socket.addEventListener('close',()=>{if(this.socket!==socket)return;this.id=null;this.players.clear();this.npcs=[];this.target=null;this.onStatus('disconnected');});
  socket.addEventListener('error',()=>{if(this.socket===socket)this.onStatus('failed','Не удалось подключиться к серверу.');});
 }
 get me(){return this.players.get(this.id);}
 send(packet){if(!this.id||this.socket?.readyState!==1)return false;this.socket.send(JSON.stringify(packet));return true;}
 move(dx,dz,run=false){if(![dx,dz].every(n=>Number.isFinite(n)&&Math.abs(n)<=1))return false;return this.send({type:'move',dx,dz,run});}
 action(action){return ['jump','kneel'].includes(action)&&this.send({type:'action',action});}
 close(){const socket=this.socket;this.socket=null;this.id=null;this.players.clear();this.npcs=[];this.target=null;if(socket&&socket.readyState<2)socket.close();this.onStatus('disconnected');}
}

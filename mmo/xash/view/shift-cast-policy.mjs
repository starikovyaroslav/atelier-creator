// Permit larger, actual weighted Studio v10 cast assets only when explicit
// manifest provenance and strict native format bounds match. Old roster
// remains capped. Native motion stride is measured from the imported clip.
export function validateCastBytes(item,bytes,{artCast=false}={}){
 const weighted=artCast&&(['ual-retarget-v1','cmu-07-04-retarget-v1','cmu-07-04-planted-v1'].includes(item.motion)||(['arrakis-guide','shift-resident'].includes(item.style)&&item.motion==='rocketbox-female-neutral-v1'&&item.walkSourceSHA==='e210c9e34949a4eacad0a85021d4d1a59aab177ca1737e6038309896147ebae2'));
 const max=weighted?4*1024*1024:2**21;
 if(!(bytes instanceof Uint8Array)||bytes.length<244||bytes.length>max||String.fromCharCode(...bytes.slice(0,4))!=='IDST')throw Error('Модель не прошла контроль');
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),flags=v.getUint32(136,true);
 if(v.getInt32(4,true)!==10||v.getInt32(72,true)!==bytes.length)throw Error('Неверный Studio заголовок');
 if(artCast&&!weighted&&(flags>>>30)===3)throw Error('Неизвестный тип взвешенного персонажа');
 if(weighted){
  const bones=v.getInt32(140,true),seq=v.getInt32(164,true),groups=v.getInt32(172,true);
  if((flags>>>30)!==3||bones<2||bones>128||seq!==17||groups!==1||item.bytes!==bytes.length||!Number.isFinite(item.stride)||item.stride<.5||item.stride>2.4)throw Error('Неверный взвешенный персонаж');
 }
 const height=(v.getFloat32(108,true)-v.getFloat32(96,true))/36;
 const result={weighted,stride:weighted?item.stride:Math.max(.65,Math.min(.96,.8*height/1.8))};
 if(weighted){
  const off=v.getInt32(168,true);if(off<244||off+17*176>bytes.length)throw Error('Неверный указатель анимации');
  result.durations=Array.from({length:17},(_,i)=>{
   const fps=v.getFloat32(off+i*176+32,true),frames=v.getInt32(off+i*176+56,true),duration=(frames-1)/fps;
   if(!Number.isFinite(duration)||fps<1||fps>120||frames<2||duration<.05||duration>30)throw Error('Неверная длительность анимации');
   return duration;
  });
 }
 if(weighted&&item.turnMotion&& !['cmu-69-17','rocketbox-female-left-90'].includes(item.turnMotion))throw Error('Неизвестный клип поворота');
 if(weighted&&item.turnMotion==='rocketbox-female-left-90'&&(!['shift-ration','arrakis-guide','shift-resident'].includes(item.style)||item.turnSourceSHA!=='240d68bd4ef3ab65a7307256fb733b16bd66b8e2c0e6a437d412cd157e1096c9'))throw Error('Неверный источник поворота');
 if(weighted&&['cmu-69-17','rocketbox-female-left-90'].includes(item.turnMotion)){
  const off=v.getInt32(168,true)+13*176;
  if(off<244||off+176>bytes.length)throw Error('Неверный указатель анимации поворота');
  const name=String.fromCharCode(...bytes.slice(off,off+32)).split('\0')[0];
  const fps=v.getFloat32(off+32,true),frames=v.getInt32(off+56,true),duration=(frames-1)/fps,h=item.turnHeading;
  if(name!=='turn'||!Number.isFinite(duration)||duration<.5||duration>3||Math.abs(duration-item.turnDuration)>.02||!Array.isArray(h)||h.length!==frames||h.length>120||h[0]!==0||!h.every(x=>Number.isFinite(x)&&Math.abs(x)<=135)||h.at(-1)<65||h.at(-1)>125)throw Error('Неверный реальный клип поворота');
  result.turn={duration,heading:[...h]};
 }
 return result;
}

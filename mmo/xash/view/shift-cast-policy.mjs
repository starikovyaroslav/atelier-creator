// Permit larger, actual weighted Studio v10 cast assets only when explicit
// manifest provenance and strict native format bounds match. Old roster
// remains capped. Native motion stride is measured from the imported clip.
export function validateCastBytes(item,bytes,{artCast=false}={}){
 const weighted=artCast&&item.motion==='ual-retarget-v1';
 const max=weighted?4*1024*1024:2**21;
 if(!(bytes instanceof Uint8Array)||bytes.length<244||bytes.length>max||String.fromCharCode(...bytes.slice(0,4))!=='IDST')throw Error('Модель не прошла контроль');
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),flags=v.getUint32(136,true);
 if(v.getInt32(4,true)!==10||v.getInt32(72,true)!==bytes.length)throw Error('Неверный Studio заголовок');
 if(weighted){
  const bones=v.getInt32(140,true),seq=v.getInt32(164,true),groups=v.getInt32(172,true);
  if((flags>>>30)!==3||bones<2||bones>128||seq!==17||groups!==1||item.bytes!==bytes.length||!Number.isFinite(item.stride)||item.stride<.5||item.stride>2.4)throw Error('Неверный взвешенный персонаж');
 }
 const height=(v.getFloat32(108,true)-v.getFloat32(96,true))/36;
 return {weighted,stride:weighted?item.stride:Math.max(.65,Math.min(.96,.8*height/1.8))};
}

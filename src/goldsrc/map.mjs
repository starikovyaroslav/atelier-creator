// Rewrite one fixed-width model name in the original lab's entity lump.
// Geometry, lightmaps, visibility and all other BSP data remain byte-identical.
export function patchLabMapModel(bytes,newModelPath){
 if(!(bytes instanceof Uint8Array)||bytes.length<124||!/^models\/atelier_[0-9]{6}\.mdl$/.test(newModelPath))throw new Error('Некорректный путь лабораторной модели');
 const out=bytes.slice(),view=new DataView(out.buffer);
 const start=view.getInt32(4,true),size=view.getInt32(8,true);
 if(view.getInt32(0,true)!==30||start<124||size<=0||start+size>out.length)throw new Error('Некорректная карта BSP30');
 const original='models/atelier_statue.mdl';const enc=new TextEncoder(),needle=enc.encode(original),replacement=enc.encode(newModelPath);
 if(needle.length!==replacement.length)throw new Error('Длина пути изменилась');
 let match=-1;
 for(let i=start;i<=start+size-needle.length;i++){
  if(needle.every((byte,j)=>out[i+j]===byte)){if(match!==-1)throw new Error('В карте несколько одинаковых моделей');match=i;}
 }
 if(match===-1)throw new Error('Модель лаборатории не найдена в BSP');
 out.set(replacement,match);return out;
}

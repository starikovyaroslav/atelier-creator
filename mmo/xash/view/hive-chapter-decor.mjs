// Original already verified Atrium kit reuses consistent sector language.
// Placements hug structural pillars, overhead ribs or walls; never cover
// the walkable floor or physical interaction anchor.
const b=(x,y,z,yaw=0)=>['atrium_banner',x,y,z,yaw],l=(x,y,z,yaw=0)=>['atrium_lantern',x,y,z,yaw],c=(x,y,z,yaw=0)=>['atrium_carriage',x,y,z,yaw];
export const CHAPTER_DECOR=Object.freeze({
 tithe:[b(-6.2,7.9,16.23),b(6.2,7.9,16.23),b(-6.2,7.9,-15.25),b(6.2,7.9,-15.25),l(-6.2,3.9,5.3),l(6.2,3.9,5.3),l(-6.2,3.9,-5.7),l(6.2,3.9,-5.7),c(0,11.1,-15.8)],
 vox:[l(-6,3.3,10.4),l(6,3.3,10.4),l(-6,3.3,2.4),l(6,3.3,2.4),l(-6,3.3,-5.6),l(6,3.3,-5.6),b(-15,8,-21.7),b(15,8,-21.7)],
 verdict:[b(-8,8.3,13.2),b(8,8.3,13.2),b(-8,8.3,-6.15),b(8,8.3,-6.15),b(-4,9.1,-22.25),b(4,9.1,-22.25),l(-8,4.2,2.2),l(8,4.2,2.2),l(-8,4.2,-7.8),l(8,4.2,-7.8)],
 epilogue:[l(-15,3.8,-15,90),l(15,3.8,-15,270),l(-15,3.8,-5,90),l(15,3.8,-5,270),l(-15,3.8,5,90),l(15,3.8,5,270),b(-12,7.5,-22.2),b(12,7.5,-22.2)]
});
export function activateChapterDecor(engine,layout){
 const items=CHAPTER_DECOR[layout.zoneId]??[];
 const minY={atrium_banner:3.06,atrium_lantern:.68,atrium_carriage:1.03};
 items.forEach(([id,x,y,z,yaw],i)=>{
  if(![x,y,z,yaw].every(Number.isFinite)||y-minY[id]<2.5||x<layout.bounds.x[0]||x>layout.bounds.x[1]||z<layout.bounds.z[0]||z>layout.bounds.z[1])throw Error('Декор вне безопасной зоны');
  engine.em.command('hive_static '+[i+8,id,(x*36).toFixed(3),(-z*36).toFixed(3),(y*36).toFixed(3),yaw,0].join(' '));
 });document.body.dataset.chapterDecorCount=String(items.length);
}

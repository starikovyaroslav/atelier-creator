// Camera beats in authored metre coordinates. No player displacement,
// rewards, gates or story flags are changed by a scene.
export const CHAPTER_INTROS=Object.freeze({
 tithe:{id:'hive.tithe.intro',shots:[{at:0,eye:[0,5.6,16],look:[0,6,-20],caption:'ДЕСЯТИНА · Три наряда, один пропавший мешок.'},{at:2400,eye:[0,3.4,18],look:[-10,1.4,9],caption:'Мара ждёт в западном отсеке.'},{at:4600,eye:[0,1.78,20],look:[0,1.78,-20],caption:'Смена продолжается.'}]},
 vox:{id:'hive.vox.intro',shots:[{at:0,eye:[0,6.5,17],look:[0,5,-18],caption:'ГОЛОСА В СТАТИКЕ · Машины работают, связь молчит.'},{at:2200,eye:[0,3.5,18],look:[-10,1.4,10],caption:'Сигма · Дежурный техник.'},{at:4400,eye:[0,1.78,20],look:[0,1.78,-20],caption:'Найдите источник неисправности.'}]},
 verdict:{id:'hive.verdict.intro',shots:[{at:0,eye:[0,6.2,18],look:[0,6,-13],caption:'ЦЕНА ПОРЯДКА · Под двумя печатями скрываются разные судьбы.'},{at:2400,eye:[0,3.2,19],look:[0,1,11],caption:'Изучите дело. Выслушайте обе стороны.'},{at:4600,eye:[0,1.78,20],look:[0,1.78,-20],caption:'Совет ожидает пилигрима.'}]},
 epilogue:{id:'hive.epilogue.intro',shots:[{at:0,eye:[0,5,16],look:[0,5,-22],caption:'ПОСЛЕ СМЕНЫ · Жилой квартал.'},{at:2200,eye:[0,3,18],look:[-12,1.4,0],caption:'Результат ваших решений находится здесь.'},{at:4400,eye:[0,1.78,20],look:[0,1.78,-20],caption:'Последний разговор.'}]}
});
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
export function chapterSceneSample(spec,time){
 const shots=spec.shots,last=shots.at(-1);if(time>=last.at)return{done:true,caption:last.caption,view:null};
 let i=0;while(i+1<shots.length&&time>=shots[i+1].at)i++;
 const a=shots[i],b=shots[i+1],u=Math.max(0,Math.min(1,(time-a.at)/(b.at-a.at))),smooth=u*u*(3-2*u),eye=mix(a.eye,b.eye,smooth),look=mix(a.look,b.look,smooth);
 const dx=look[0]-eye[0],dy=look[1]-eye[1],dz=look[2]-eye[2];
 return{done:false,caption:a.caption,view:[eye[0]*36,-eye[2]*36,eye[1]*36,-Math.atan2(dy,Math.hypot(dx,dz))*180/Math.PI,Math.atan2(-dz,dx)*180/Math.PI]};
}

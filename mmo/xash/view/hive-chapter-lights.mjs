// Native accent lights are bounded and attached to authored architectural
// objects. Their dynamic contribution drives the existing world normal shader.
export const CHAPTER_LIGHTS=Object.freeze({
 'shift-reconstruction':[[0,4.88,19.095,205,193,163,188],[0,4.56,11.79,136,174,187,190],[0,5.20,3.21,245,197,142,248],[0,5.7,-5.76,247,170,78,210],[-4.6,3.6,-5.8,238,164,85,150],[4.6,3.6,-5.8,238,164,85,150],[-13,3.6,-1,126,190,196,210],[14,3,-3,93,190,192,225]],
 'shift-art':[[0,3.8,3,225,178,108,260],[0,6,13,198,190,153,290],[-13,4.8,-1,126,200,196,220],[-12,2,12,150,210,181,180],[14,3,-3,93,190,212,240],[10,4,10,105,170,192,220],[0,4,-8,236,158,89,270],[-4,3,-15,226,182,111,250]],
 tithe:[[0,6,18,190,122,68,310],[-12,2.7,2.6,224,176,99,220],[12,2.7,2.6,154,200,181,220],[0,4,-10,147,212,196,250],[0,5,-20,245,162,77,220]],
 vox:[[0,5,15,92,178,237,300],[-10,2.8,2,117,208,232,240],[10,3,8,219,143,69,220],[-12,3,-6,240,151,83,240],[0,5.4,-18,102,232,214,290]],
 verdict:[[0,6,15,230,165,96,360],[-13,3,1,161,192,204,260],[13,3,1,235,184,118,260],[0,5,-13,240,199,115,315]],
 epilogue:[[0,5,11,199,182,141,300],[-14,3,5,240,165,88,220],[14,3,-5,238,172,100,220],[0,5,-20,134,192,215,320]],
 basin:[[-13,3.5,26,251,203,143,220],[-18,3,8,170,193,199,230],[18,3,-12,165,221,211,220]]
});
export function activateChapterLights(engine,zone){
 const items=CHAPTER_LIGHTS[zone]??[];
 items.forEach(([x,y,z,r,g,b,rad],i)=>engine.em.command('hive_chapter_light '+[i,(x*36).toFixed(2),(-z*36).toFixed(2),(y*36).toFixed(2),r,g,b,rad].join(' ')));
 document.body.dataset.chapterLightCount=String(items.length);
}

// Reuse two gate accents while in the service gallery; restore their exact
// prior values outside. Practical wall lens, existing left sconce, native shaft.
const SERVICE_LIGHTS={4:[17.2,3.35,4.35,242,169,101,195],5:[7.8,3.2,5.1,155,192,185,160],7:[14,3,-3,120,187,174,205]};
export function setShiftServiceLighting(engine,active){
 for(const i of [4,5,7]){const [x,y,z,r,g,b,rad]=active?SERVICE_LIGHTS[i]:CHAPTER_LIGHTS['shift-reconstruction'][i];engine.em.command('hive_chapter_light '+[i,(x*36).toFixed(2),(-z*36).toFixed(2),(y*36).toFixed(2),r,g,b,rad].join(' '));}
 document.body.dataset.shiftR14Lighting=active?'service':'original';
}

// R17: existing queue wall practical, native AT_LIGHT source faces
// 14149/15610–13 centre[-210.5,-218,127], use remote gate accent slot3
// only inside queue. Existing service slot4/5/7 lease is independent.
const QUEUE_LIGHT=[-210.5/36,126.5/36,218/36,232,174,112,146];
export function setShiftQueueLighting(engine,active){
 const [x,y,z,r,g,b,rad]=active?QUEUE_LIGHT:CHAPTER_LIGHTS['shift-reconstruction'][3];
 engine.em.command('hive_chapter_light '+[3,(x*36).toFixed(2),(-z*36).toFixed(2),(y*36).toFixed(2),r,g,b,rad].join(' '));
 document.body.dataset.shiftR17QueueLighting=active?'queue':'original';
}
export function shiftQueueLightingAt(position){
 return !!position&&[position.x,position.y,position.z].every(Number.isFinite)&&position.x>=-7.0&&position.x<=-1.8&&position.z>=4.5&&position.z<=10.8&&position.y>=-.8&&position.y<=2.5;
}

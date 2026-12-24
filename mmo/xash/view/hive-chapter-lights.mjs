// Native accent lights are bounded and attached to authored architectural
// objects. Their dynamic contribution drives the existing world normal shader.
export const CHAPTER_LIGHTS=Object.freeze({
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

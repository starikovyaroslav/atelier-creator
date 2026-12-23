// Install before the Emscripten runtime. SDL also listens to mouse events;
// only the explicitly selected desktop FPS camera owns a locked mouse.
let callback=null;
export function installFPSLookCapture(canvas){
 window.addEventListener('mousemove',event=>{
  if(!callback||document.pointerLockElement!==canvas)return;
  callback(event);event.stopImmediatePropagation();
 },true);
}
export function setFPSLookHandler(fn){callback=typeof fn==='function'?fn:null;}

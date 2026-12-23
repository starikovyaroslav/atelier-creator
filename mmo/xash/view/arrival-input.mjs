// Story-only desktop input boundary. Install before SDL/WebAssembly starts.
// An unlocked menu cursor must never become native relative look input.
export function installArrivalLookGate(canvas,clock=()=>performance.now()){
 let lockAt=-Infinity,locked=false;
 const sync=()=>{locked=document.pointerLockElement===canvas;lockAt=locked?clock():-Infinity;};
 const gate=event=>{
  if(document.pointerLockElement!==canvas||!locked||clock()-lockAt<80)event.stopImmediatePropagation();
 };
 document.addEventListener('pointerlockchange',sync);
 window.addEventListener('mousemove',gate,true);
 window.addEventListener('pointermove',gate,true);
 return ()=>{document.removeEventListener('pointerlockchange',sync);window.removeEventListener('mousemove',gate,true);window.removeEventListener('pointermove',gate,true);};
}

export function menuFocusables(panel){
 return [...panel.querySelectorAll('button:not([disabled]),a[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex="0"]')]
  .filter(e=>e.tabIndex>=0&&e.getClientRects().length&&!e.closest('[hidden]'));
}
export function cycleMenuFocus(panel,backward=false){
 const list=menuFocusables(panel);if(!list.length)return false;
 const at=list.indexOf(document.activeElement);
 const index=at<0?(backward?list.length-1:0):(at+(backward?-1:1)+list.length)%list.length;
 list[index].focus({preventScroll:true});return true;
}

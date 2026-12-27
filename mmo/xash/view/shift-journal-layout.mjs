// Shift modal navigation only. The actual native movement adapter never receives
// a consumed journal scroll key; closed/dialogue controls retain their routing.
export function shiftModalFocusNext(options,active,reverse=false){
 if(!Array.isArray(options)||!options.length)return null;
 const i=options.indexOf(active),n=options.length;
 return options[i<0?(reverse?n-1:0):(i+(reverse?-1:1)+n)%n];
}
export function shiftJournalScrollKey(region,code){
 if(!region||!Number.isFinite(region.clientHeight)||!Number.isFinite(region.scrollHeight))return false;
 const max=Math.max(0,region.scrollHeight-region.clientHeight),step=Math.max(32,Math.floor(region.clientHeight*.75));
 const delta={ArrowUp:-40,ArrowDown:40,PageUp:-step,PageDown:step,Home:-max,End:max};
 if(!Object.hasOwn(delta,code))return false;
 region.scrollTop=Math.max(0,Math.min(max,region.scrollTop+delta[code]));return true;
}

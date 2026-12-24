import vox from './vox-layout.json' with {type:'json'};
import verdict from './verdict-layout.json' with {type:'json'};
import epilogue from './epilogue-layout.json' with {type:'json'};
import tithe from './tithe-layout.json' with {type:'json'};
import {campaignFromArrival,readHiveCampaign,writeHiveCampaign} from './hive-campaign-state.mjs';
import {readArrivalSave} from './arrival-chapter.mjs';
export const NATIVE_HIVE_LAYOUTS=Object.freeze({tithe,vox,verdict,epilogue});
export const nativeChapterUrl=id=>'/xash/?chapter='+encodeURIComponent(id);
export function continuation(storage=localStorage){
 const current=readHiveCampaign(storage);
 if(current.status==='ready')return NATIVE_HIVE_LAYOUTS[current.state.chapter]?{status:'ready',chapter:current.state.chapter,save:current.save}: {status:'unavailable',chapter:current.state.chapter};
 if(current.status==='invalid')return{status:'invalid'};
 const arrival=readArrivalSave(storage);
 if(arrival.status!=='ready'||arrival.save.progress.stage!=='complete')return{status:'unavailable'};
 return{status:'ready',chapter:'tithe',save:campaignFromArrival(arrival.save)};
}
export function enterCampaign(storage=localStorage){
 const next=continuation(storage);
 if(next.status!=='ready'||!writeHiveCampaign(storage,next.save))return null;
 return nativeChapterUrl(next.chapter);
}

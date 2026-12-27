// R34: actual same-origin Web Lock, no localStorage pseudo-CAS fallback.
// A handle owns an exclusive writer lease until release/pagehide. Live native
// commits are synchronous and require active lease; second tab cannot start.
import {SHIFT_CAMPAIGN_KEY,shiftCampaignDomain} from './shift-campaign-domain.mjs';
export const R34_LOCK_NAME=SHIFT_CAMPAIGN_KEY+'.writer';
export function acquireR34Writer({locks=globalThis.navigator?.locks,lifecycle=globalThis.window,onRestored=()=>globalThis.location?.reload()}={}){
 if(!locks||typeof locks.request!=='function')return Promise.resolve({status:'unsupported'});
 return new Promise(resolve=>{
  let settled=false,active=false,finish=null,unloaded=false;
  const settle=x=>{if(!settled){settled=true;resolve(x);}};
  const release=()=>{if(!active)return;active=false;finish?.();};
  const pagehide=()=>{unloaded=true;release();if(!settled)settle({status:'closed'});};
  const pageshow=e=>{if(unloaded&&e.persisted)onRestored();};
  lifecycle?.addEventListener('pagehide',pagehide,{once:true});
  lifecycle?.addEventListener('pageshow',pageshow);
  function detach(){lifecycle?.removeEventListener('pagehide',pagehide);if(!unloaded)lifecycle?.removeEventListener('pageshow',pageshow);}
  try{
   Promise.resolve(locks.request(R34_LOCK_NAME,{mode:'exclusive',ifAvailable:true},async lock=>{
    if(unloaded){settle({status:'closed'});return;}
    if(!lock){settle({status:'busy'});return;}
    active=true;const done=new Promise(r=>{finish=r;});
    const lease={status:'ready',get active(){return active;},release,domain:Object.freeze({...shiftCampaignDomain,write:(storage,save)=>active&&shiftCampaignDomain.write(storage,save)})};
    settle(lease);await done;
   })).catch(()=>{active=false;settle({status:'unavailable'});}).finally(()=>{active=false;detach();});
  }catch{active=false;detach();settle({status:'unavailable'});}
 });
}
export function r34WriterMessage(status){return status==='busy'?'Личное дело уже открыто в другой вкладке. Закройте её и попробуйте снова.':status==='unsupported'?'Браузер не предоставляет безопасную блокировку сохранений. Откройте игру в браузере с Web Locks.':status==='closed'?'Страница закрыта. Откройте личное дело снова.':'Не удалось получить безопасный доступ к сохранению. Ничего не изменено.';}

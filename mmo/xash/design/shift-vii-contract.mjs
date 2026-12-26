// R1.01 authoring graph for the redesigned Shift VII. This is a design and
// domain reachability contract, not the live chapter or a native action API.
// Stable legacy aggregate facts and decisions map to the existing save.
const action=(id,target,verb,requires=[],facts=[],more={})=>Object.freeze({id,target,verb,requires:Object.freeze(requires),facts:Object.freeze(facts),...more});
export const STABLE_FACTS=Object.freeze(['entrySlip','testimony','sealEvidence','auditReceipt','permit','rationReceipt']);
export const FACTS=Object.freeze([...STABLE_FACTS,'workerCopy','witnessCounterCopy','serviceAccess','panelRecordedSignal','archiveRule','archiveCounterCopy']);
export const STABLE_DECISIONS=Object.freeze(['legal','witness']);
export const ACTIONS=Object.freeze([
 action('accept','clerk','receive-slip',[],['entrySlip']),
 // Social path: two independent documents/sources, not two dialogue answers.
 action('listen','worker','quick-talk',['entrySlip'],['testimony']),
 action('worker-copy','worker','inspect-slip',['testimony'],['workerCopy','sealEvidence']),
 action('confirm-witness','queue-witness','ask-for-counter-copy',['testimony','workerCopy'],['witnessCounterCopy','auditReceipt']),
 // Technical path: a physical state change/measurement, then receipt.
 action('service-access','engineer','request-access',['entrySlip'],['serviceAccess']),
 action('record-signal','service-panel','manipulate-panel',['serviceAccess'],['panelRecordedSignal']),
 action('print-counter-copy','service-panel','take-copy',['panelRecordedSignal'],['auditReceipt','sealEvidence']),
 // Public protocol path: read, inspect, compare; no privileged skill needed.
 action('read-rule','public-regulation','inspect',['entrySlip'],['archiveRule']),
 action('inspect-seal','public-registry','inspect-slip',['archiveRule'],['sealEvidence']),
 action('archive-copy','public-archive','compare-records',['archiveRule','sealEvidence'],['archiveCounterCopy','auditReceipt']),
 // Skill actions are optional and open shortcuts only. Baseline no skill path exists.
 action('skill-trust-copy','worker','request-trust-copy',['testimony'],['workerCopy','sealEvidence'],{skill:'communication'}),
 action('skill-selftest','service-panel','self-test',['serviceAccess'],['panelRecordedSignal'],{skill:'technique'}),
 action('skill-regulation','public-registry','request-authorised-copy',['entrySlip'],['archiveRule','sealEvidence'],{skill:'protocol'}),
 action('skill-observe-seal','public-registry','inspect-seal',['entrySlip'],['archiveRule','sealEvidence'],{skill:'observation'}),
 // Optional individual stories do not grant evidence or XP.
 action('ivo-home','worker','optional-conversation',['testimony'],[],{optional:true}),
 action('rem-blackout','engineer','optional-conversation',['serviceAccess'],[],{optional:true}),
 action('witness-risk','queue-witness','optional-conversation',['workerCopy'],[],{optional:true}),
 action('registry-deduction','public-regulation','optional-inspect',['archiveRule'],[],{optional:true}),
 // Exactly once; two legitimate endings remain compatible with current saves.
 action('legal','clerk','present-authorised-slip',['entrySlip','sealEvidence','auditReceipt'],['permit'],{decision:'legal'}),
 action('witness','clerk','present-corroborated-witness',['entrySlip','testimony','auditReceipt'],['permit'],{decision:'witness'}),
 action('ration','ration','receive-ration',['permit'],['rationReceipt']),
 // Optional after-ration personal choice. It never changes official access.
 action('share-personal-ration','worker','split-personal-ration',['rationReceipt'],[],{optional:true,afterDecision:'legal',exclusive:'personal-ration'}),
 action('keep-personal-ration','worker','retain-personal-ration',['rationReceipt'],[],{optional:true,afterDecision:'legal',exclusive:'personal-ration'}),
 // The copy is physically borrowed; returning it does not erase any filed evidence.
 action('return-witness-copy','queue-witness','return-borrowed-copy',['rationReceipt','witnessCounterCopy'],[],{optional:true,afterDecision:'witness',exclusive:'witness-copy-custody'}),
 action('retain-witness-copy','queue-witness','retain-borrowed-copy',['rationReceipt','witnessCounterCopy'],[],{optional:true,afterDecision:'witness',exclusive:'witness-copy-custody'}),
 action('exit','exit','depart',['permit','rationReceipt'],[],{finish:true})
]);
export const TARGETS=Object.freeze(['clerk','worker','queue-witness','engineer','service-panel','public-regulation','public-registry','public-archive','ration','exit']);
export const SKILLS=Object.freeze(['communication','technique','protocol','observation']);
export const PROJECTIONS=Object.freeze({
 legal:{gate:'player-admitted',ivo:'waiting',ration:'player-only',social:'authority-trust'},
 witness:{gate:'player-and-ivo-admitted',ivo:'admitted',ration:'player-and-ivo',social:'resident-trust'}
});
export const initial=()=>({facts:[],used:[],decision:null,completed:false});
const has=(s,k)=>s.facts.includes(k);
export function available(s,skills=[]){if(s.completed)return[];return ACTIONS.filter(a=>!s.used.includes(a.id)&&(s.decision?['ration','exit'].includes(a.id)||a.afterDecision===s.decision:!a.afterDecision)&&(!a.exclusive||!ACTIONS.some(x=>x.exclusive===a.exclusive&&s.used.includes(x.id)))).filter(a=>a.requires.every(k=>has(s,k))&&(!a.skill||skills.includes(a.skill))&&(!a.decision||!s.decision));}
// Domain preview only: runtime must independently authorize each verb with
// a native trace, object state and correct target. Never call this from UI.
export function applyDesign(s,id,skills=[]){const a=available(s,skills).find(a=>a.id===id);if(!a)return null;return {facts:[...new Set([...s.facts,...a.facts])].sort(),used:[...s.used,a.id].sort(),decision:a.decision??s.decision,completed:a.finish===true};}
export function transitionProjection(s){return s.decision?PROJECTIONS[s.decision]:null;}
export function validateDefinition(){const ids=new Set();for(const a of ACTIONS){if(ids.has(a.id)||!TARGETS.includes(a.target)||!a.verb||a.requires.some(f=>!FACTS.includes(f))||a.facts.some(f=>!FACTS.includes(f))||(a.skill&&!SKILLS.includes(a.skill))||(a.decision&&!STABLE_DECISIONS.includes(a.decision)))throw Error('Invalid authored action: '+a.id);ids.add(a.id);}for(const id of [...STABLE_DECISIONS,'accept','ration','exit'])if(!ids.has(id))throw Error('Missing stable action '+id);return true;}

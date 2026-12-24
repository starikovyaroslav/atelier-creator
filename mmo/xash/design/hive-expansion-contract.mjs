// R7 preproduction dependency model. Designed to be independent of runtime
// and native proof implementation. All future actions must be authorized by
// physical movement/trace and verified object proof; these design transitions
// must never be called as gameplay or save migration.
const action=(id,target,requires=[],more={})=>Object.freeze({id,target,requires,...more});
const CHAPTERS=Object.freeze({
 tithe:[action('inspect-label','cargo-a'),action('read-ledger','ledger',['inspect-label']),action('measure-load','scale',['inspect-label']),action('sari-account','sari',['inspect-label']),
  action('official-report','supervisor',['read-ledger'],{choice:'tithe',result:'official'}),
  action('redistribute','supervisor',['measure-load','sari-account'],{choice:'tithe',result:'redistribute'}),
  action('negotiated-correction','supervisor',['read-ledger','measure-load','sari-account'],{choice:'tithe',result:'negotiated'}),
  action('tithe-exit','freight-exit',[],{decision:'tithe',next:'vox'})],
 vox:[action('inspect-fault','relay'),action('seat-module','relay',['inspect-fault']),action('verify-module','relay-indicator',['seat-module'],{choice:'vox',result:'module'}),
  action('inspect-auxiliary','auxiliary',['inspect-fault']),action('route-auxiliary','auxiliary',['inspect-auxiliary']),action('verify-auxiliary','aux-indicator',['route-auxiliary'],{choice:'vox',result:'auxiliary'}),
  action('vox-exit','lift-exit',[],{decision:'vox',next:'verdict'})],
 verdict:[action('present-stock','evidence-table'),action('present-signal','evidence-table'),action('resident-testimony','resident-delegate'),
  action('authority','council',['present-stock','present-signal'],{choice:'verdict',result:'authority'}),
  action('residents','council',['present-stock','resident-testimony'],{choice:'verdict',result:'residents'}),
  action('compromise','council',['present-stock','present-signal','resident-testimony'],{choice:'verdict',result:'compromise'}),
  action('council-exit','council-exit',[],{decision:'verdict',next:'epilogue'})],
 epilogue:[action('observe-allocation','allocation-marker'),action('observe-vox','relay-marker'),action('observe-resident','resident-marker'),
  action('visit-authority','admin-passage',[],{outcome:['authority','compromise']}),
  action('visit-residential','resident-passage',[],{outcome:['residents','compromise']}),
  action('epilogue-exit','district-exit',['observe-allocation','observe-vox','observe-resident'],{finish:true,requiresPassage:true})]
});
export function expansionInitial(shift){if(!['legal','witness'].includes(shift))throw Error('Requires accepted upstream decision');return{chapter:'tithe',shift,used:{},decisions:{},finished:false};}
export function expansionActions(s){if(s.finished)return[];return CHAPTERS[s.chapter].filter(a=>!s.used[a.id]&&a.requires.every(k=>s.used[k])&&(!a.choice||!s.decisions[a.choice])&&(!a.decision||s.decisions[a.decision])&&(!a.outcome||a.outcome.includes(s.decisions.verdict))&&(!a.requiresPassage||s.used['visit-authority']||s.used['visit-residential']));}
export function expansionApply(s,id){const a=expansionActions(s).find(x=>x.id===id);if(!a)return null;const n=structuredClone(s);n.used[id]=true;if(a.choice)n.decisions[a.choice]=a.result;if(a.next)n.chapter=a.next;if(a.finish)n.finished=true;return n;}
export const expansionProjection=s=>({
 shift:ivoProjection(s.shift),
 freight:{official:'official-ledger',redistribute:'local-stock',negotiated:'corrected-ledger-and-stock'}[s.decisions.tithe]??null,
 relay:{module:'local-relay',auxiliary:'auxiliary-node'}[s.decisions.vox]??null,
 allocation:{authority:'administrative-priority',residents:'residential-priority',compromise:'balanced-priority'}[s.decisions.verdict]??null
});
function ivoProjection(shift){return shift==='witness'?'admitted':'waiting';}

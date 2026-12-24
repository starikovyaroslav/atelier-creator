// R1.07 native panel domain. Actual setting changes and matched reading
// are required; a wrong configuration never creates a counter record.
export const PANEL_CHANNELS=Object.freeze([
 Object.freeze({id:'A',sector:'IV',pulses:8,expected:4}),
 Object.freeze({id:'B',sector:'VII',pulses:12,expected:6}),
 Object.freeze({id:'C',sector:'IX',pulses:15,expected:5})
]);
const allowedMultipliers=[1,2,3,4];
const correct=(channel,multiplier)=>{const row=PANEL_CHANNELS.find(r=>r.id===channel);return row?.sector==='VII'&&row.pulses/multiplier===row.expected;};
export class PanelSession{
 constructor(){this.channel='A';this.multiplier=1;this.result='idle';this.closed=false;}
 select(channel){if(this.closed||!PANEL_CHANNELS.some(r=>r.id===channel))return false;this.channel=channel;this.result='idle';return true;}
 turn(multiplier){if(this.closed||!allowedMultipliers.includes(multiplier))return false;this.multiplier=multiplier;this.result='idle';return true;}
 get reading(){const row=PANEL_CHANNELS.find(r=>r.id===this.channel);return {sector:row.sector,pulses:row.pulses,expected:row.expected,measured:row.pulses/this.multiplier};}
 confirm(){if(this.closed)return false;const pass=correct(this.channel,this.multiplier);this.result=pass?'matched':'mismatch';return pass;}
 proof(){return !this.closed&&this.result==='matched'?{channel:this.channel,multiplier:this.multiplier,confirmed:true}:null;}
 close(){this.closed=true;}
}
export function verifyPanelProof(p){return !!p&&Object.keys(p).length===3&&p.confirmed===true&&allowedMultipliers.includes(p.multiplier)&&correct(p.channel,p.multiplier);}

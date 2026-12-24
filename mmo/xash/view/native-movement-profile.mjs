import {nativeStoryBindingCommands,storyBindingControls} from './story-bindings.mjs';
// Real Xash input commands; no JS velocity, teleports, synthetic jumps or
// bypass of the pinned HLSDK air acceleration and bunnyhop speed limit.
export const MOVE_KEYS=Object.freeze(['KeyW','KeyA','KeyS','KeyD','Space','ControlLeft','ControlRight','KeyC','ShiftLeft','ShiftRight','ArrowUp','ArrowDown','ArrowLeft','ArrowRight']);
export const RELEASE_NATIVE_MOVEMENT=Object.freeze(['-forward','-back','-moveleft','-moveright','-jump','-duck','-speed','-left','-right','-use']);
export function nativeMovementCommands(profile='measured',wheelJump=false,bindings=null){
 if(!['measured','classic'].includes(profile))throw Error('Invalid native movement profile');
 const speed=profile==='classic'?400:120;
 return [...RELEASE_NATIVE_MOVEMENT,'bind SPACE +jump','bind CTRL +duck','bind c +duck','bind SHIFT +speed','cl_movespeedkey 0.3',`cl_forwardspeed ${speed}`,`cl_backspeed ${speed}`,`cl_sidespeed ${speed}`,wheelJump?'bind MWHEELDOWN +jump':'unbind MWHEELDOWN',...nativeStoryBindingCommands(bindings)];
}

// Settings take effect on the next chapter entry, so changing a menu never
// injects impulses or alters a running frame's native physics.
export function movementSettingsControls(settings,onChange){
 const make=(tag,text)=>{const n=document.createElement(tag);if(text)n.textContent=text;return n;};
 const group=make('div');group.className='arrival-settings';
 const row=(label,input)=>{const e=make('label');e.className='arrival-setting';e.append(make('span',label),input);group.append(e);};
 const select=make('select');for(const [value,title] of [['classic','Классический GoldSrc'],['measured','Спокойное исследование']]){const o=make('option',title);o.value=value;select.append(o);}
 select.value=settings.movement;select.onchange=()=>{settings.movement=select.value;onChange(settings);};row('Режим движения (со следующего входа)',select);
 const wheel=make('input');wheel.type='checkbox';wheel.checked=settings.wheelJump;wheel.onchange=()=>{settings.wheelJump=wheel.checked;onChange(settings);};row('Прыжок колесом мыши (со следующего входа)',wheel);group.append(storyBindingControls(settings,onChange));
 return group;
}

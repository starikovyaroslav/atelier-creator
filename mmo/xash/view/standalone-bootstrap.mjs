// Private, non-combat bootstrap experiment. Original config for the pinned
// Xash engine's public delta grammar; not copied from Valve demo data.
// No audio, textures, maps or models from Uplink are loaded by this path.
const utf8=new TextEncoder();
const fields=(names,kind,bits,multiplier=1)=>names.split(/\s+/).filter(Boolean).map(name=>({name,kind,bits,multiplier}));
const vec=(names,kind='DT_FLOAT | DT_SIGNED',bits=24,multiplier=32)=>fields(names.split(/\s+/).flatMap(name=>[0,1,2].map(i=>name+'['+i+']')).join(' '),kind,bits,multiplier);
const ints=(names,bits=16)=>fields(names,'DT_INTEGER | DT_SIGNED',bits);
const shorts=(names,bits=16)=>fields(names,'DT_SHORT | DT_SIGNED',bits);
const bytes=(names,bits=8)=>fields(names,'DT_BYTE',bits);
const floats=(names,bits=22,multiplier=64)=>fields(names,'DT_FLOAT | DT_SIGNED',bits,multiplier);
const angles=names=>vec(names,'DT_ANGLE',16,1);
const usercmd=[...shorts('lerp_msec'),...bytes('msec lightlevel impulse weaponselect'),...angles('viewangles'),...floats('forwardmove sidemove upmove'),...fields('buttons','DT_SHORT',16)];
const entity=[
 ...ints('entityType modelindex sequence colormap effects movetype rendermode renderamt renderfx body aiment owner team playerclass health spectator weaponmodel gaitsequence usehull oldbuttons onground iStepLeft weaponanim',24),
 ...shorts('skin solid'),...bytes('eflags rendercolor.r rendercolor.g rendercolor.b controller[0] controller[1] controller[2] controller[3] blending[0] blending[1]'),
 ...vec('origin velocity mins maxs basevelocity'),...angles('angles'),
 ...floats('frame scale animtime framerate friction gravity flFallVelocity fov')
];
const client=[
 ...vec('origin velocity view_ofs punchangle'),...ints('viewmodel flags waterlevel watertype bInDuck weapons flTimeStepSound flDuckTime flSwimTime waterjumptime weaponanim m_iId ammo_shells ammo_nails ammo_cells ammo_rockets tfstate pushmsec deadflag',32),
 ...floats('health maxspeed fov m_flNextAttack'),...fields('physinfo','DT_STRING',1)
];
const event=[...ints('flags entindex ducking iparam1 iparam2 bparam1 bparam2',16),...vec('origin velocity'),...angles('angles'),...floats('fparam1 fparam2')];
const inertWeapon=[...ints('m_iId m_iClip')];
const tables={usercmd_t:usercmd,entity_state_t:entity,entity_state_player_t:entity,custom_entity_state_t:entity,clientdata_t:client,event_t:event,weapon_data_t:inertWeapon};
export function standaloneDelta(){
 return Object.entries(tables).map(([name,entries])=>name+' none\n{\n'+entries.map(({name,kind,bits,multiplier})=>' DEFINE_DELTA( '+name+', '+kind+', '+bits+', '+multiplier+' )').join(',\n')+'\n}\n').join('\n');
}
export const standaloneConfig=()=>({
 'valve/hive_bootstrap.tag':utf8.encode('HIVE_ORIGINAL_BOOTSTRAP_V1\n'),
 'valve/gameinfo.txt':utf8.encode('title "HIVE"\nstartmap "hive_atrium_vii"\ntype "Single"\ngamedll "dlls/hl.dll"\ngamedll_linux "dlls/hl.so"\n'),
 'valve/default.cfg':utf8.encode('bind "w" "+forward"\nbind "a" "+moveleft"\nbind "s" "+back"\nbind "d" "+moveright"\nbind "SPACE" "+jump"\nbind "e" "+use"\nsv_footsteps 0\n'),
 'valve/valve.rc':utf8.encode('exec default.cfg\n'),
 'valve/delta.lst':utf8.encode(standaloneDelta()),
 'valve/sound/sentences.txt':utf8.encode('// No sentence audio in the standalone experiment.\n'),
 'valve/sound/materials.txt':utf8.encode('// Default concrete surface.\n'),
 'valve/sprites/hud.txt':utf8.encode('0\n'),
});

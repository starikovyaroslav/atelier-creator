"""Apply only the local Atrium gate and lift adapter to the pinned external HLSDK.
No server SDK code is vendored or shipped in the public source tree."""
import argparse,subprocess
from pathlib import Path
PIN='371cdf3b28998f4f3278d1eacd1b1250096324cc'
needle='\tentvars_t *pev = &pEntity->v;\n\n\tif( FStrEq( pcmd, "say" ) )'
replacement='''	entvars_t *pev = &pEntity->v;

	// Hive production prototype: only the specifically named story gate on
	// the local, single-player Atrium map. This does not award progress and
	// is deliberately not a multiplayer authorization mechanism.
	// Native freight lift: named entity only, on the same local-only map.
	// Read server transform/velocity; the browser never supplies a position.
	if( FStrEq( pcmd, "hive_arrival_lift_start" ) || FStrEq( pcmd, "hive_arrival_lift_sample" ) )
	{
		if( gpGlobals->maxClients == 1 && g_pGameRules &&
			!g_pGameRules->IsMultiplayer() &&
			FStrEq( STRING( gpGlobals->mapname ), "hive_atrium_vii" ))
		{
			CBaseEntity *lift = UTIL_FindEntityByTargetname( NULL, "hive_arrival_lift" );
			CBaseEntity *player = CBaseEntity::Instance( pEntity );
			if( lift && player && FStrEq( STRING( lift->pev->classname ), "func_door" ) &&
				lift->pev->movetype == MOVETYPE_PUSH )
			{
				if( FStrEq( pcmd, "hive_arrival_lift_start" ) )
				{
					FireTargets( "hive_arrival_lift", player, player, USE_ON, 0 );
					ALERT( at_console, "HIVE_ARRIVAL_LIFT_START_NATIVE\\n" );
				}
				ALERT( at_console, "HIVE_ARRIVAL_LIFT_NATIVE %.2f %.2f %.2f\\n",
					lift->pev->origin.z, lift->pev->velocity.z, lift->pev->absmin.z );
			}
		}
		return;
	}
	if( FStrEq( pcmd, "hive_arrival_gate_open" ) )
	{
		if( gpGlobals->maxClients == 1 && g_pGameRules &&
			!g_pGameRules->IsMultiplayer() &&
			FStrEq( STRING( gpGlobals->mapname ), "hive_atrium_vii" ))
		{
			CBaseEntity *player = CBaseEntity::Instance( pEntity );
			if( player )
			{
				FireTargets( "hive_arrival_exit", player, player, USE_ON, 0 );
				ALERT( at_console, "HIVE_ARRIVAL_GATE_NATIVE\\n" );
			}
		}
		return;
	}
	if( FStrEq( pcmd, "say" ) )'''
# Server ALERT(at_console) is suppressed when the player-facing runtime
# disables the developer console. Stream only the three authored native
# diagnostics through WASM stdout; native desktop keeps normal ALERT.
previous_full=replacement
for line in (
    'ALERT( at_console, "HIVE_ARRIVAL_LIFT_START_NATIVE\\n" );',
    'ALERT( at_console, "HIVE_ARRIVAL_LIFT_NATIVE %.2f %.2f %.2f\\n",\n\t\t\t\t\tlift->pev->origin.z, lift->pev->velocity.z, lift->pev->absmin.z );',
    'ALERT( at_console, "HIVE_ARRIVAL_GATE_NATIVE\\n" );',
):
    if line not in replacement:raise ValueError('Unexpected native telemetry literal')
    args=line.removeprefix('ALERT( at_console, ').removesuffix(' );')
    replacement=replacement.replace(line,'#if defined(__EMSCRIPTEN__)\n                printf('+args+'); fflush(stdout);\n#else\n                '+line+'\n#endif')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('sdk',type=Path);args=ap.parse_args()
    root=args.sdk.resolve()
    if subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()!=PIN:raise ValueError('Unexpected SDK revision')
    path=root/'dlls/client.cpp';text=path.read_text()
    if replacement not in text:
        if previous_full in text:path.write_text(text.replace(previous_full,replacement))
        elif text.count(needle)==1:path.write_text(text.replace(needle,replacement))
        else:
            original=subprocess.check_output(['git','-C',str(root),'show',PIN+':dlls/client.cpp'],text=True)
            if original.count(needle)!=1:raise ValueError('Unexpected pinned ClientCommand source')
            # Only accept a known earlier gate-only patch, not arbitrary local edits.
            lift_begin=previous_full.index('\t// Native freight lift:')
            lift_end=previous_full.index('\tif( FStrEq( pcmd, "hive_arrival_gate_open" ) )')
            previous=previous_full[:lift_begin]+previous_full[lift_end:]
            if text!=original.replace(needle,previous):raise ValueError('Unexpected ClientCommand source')
            path.write_text(original.replace(needle,replacement))
    print('Local singleplayer Atrium gate and lift adapter installed.')

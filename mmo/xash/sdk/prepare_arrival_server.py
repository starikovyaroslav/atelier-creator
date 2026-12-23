"""Apply only the local Atrium gate adapter to the pinned external HLSDK.
No server SDK code is vendored or shipped in the public source tree."""
import argparse,subprocess
from pathlib import Path
PIN='371cdf3b28998f4f3278d1eacd1b1250096324cc'
needle='\tentvars_t *pev = &pEntity->v;\n\n\tif( FStrEq( pcmd, "say" ) )'
replacement='''	entvars_t *pev = &pEntity->v;

	// Hive production prototype: only the specifically named story gate on
	// the local, single-player Atrium map. This does not award progress and
	// is deliberately not a multiplayer authorization mechanism.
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
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('sdk',type=Path);args=ap.parse_args()
    root=args.sdk.resolve()
    if subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()!=PIN:raise ValueError('Unexpected SDK revision')
    path=root/'dlls/client.cpp';text=path.read_text()
    if replacement not in text:
        if text.count(needle)!=1:raise ValueError('Unexpected ClientCommand source')
        path.write_text(text.replace(needle,replacement))
    print('Local singleplayer Atrium gate adapter installed.')

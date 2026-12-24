"""Add a narrow local-only story gate adapter after prepare_arrival_server.py.

No player displacement, weapon logic, SDK vendoring or multiplayer commands.
The native server only activates one existing map brush; RPG state/authorization
is committed in the standalone game's replay ledger before the request.
"""
import argparse,subprocess
from pathlib import Path
from prepare_arrival_server import PIN

NEEDLE='\tif( FStrEq( pcmd, "hive_arrival_gate_open" ) )'
BLOCK='''\tif( FStrEq( pcmd, "hive_shift_gate_open" ) )
\t{
\t\tif( gpGlobals->maxClients == 1 && g_pGameRules &&
\t\t\t!g_pGameRules->IsMultiplayer() &&
\t\t\t(FStrEq( STRING( gpGlobals->mapname ), "hive_shift_vii_story" ) || FStrEq( STRING( gpGlobals->mapname ), "hive_shift_vii_art" )))
\t\t{
\t\t\tCBaseEntity *gate = UTIL_FindEntityByTargetname( NULL, "hive_shift_story_gate" );
\t\t\tCBaseEntity *player = CBaseEntity::Instance( pEntity );
\t\t\tif( gate && player && FStrEq( STRING( gate->pev->classname ), "func_door" ) &&
\t\t\t\tgate->pev->movetype == MOVETYPE_PUSH )
\t\t\t{
\t\t\t\tFireTargets( "hive_shift_story_gate", player, player, USE_ON, 0 );
#if defined(__EMSCRIPTEN__)
                printf("HIVE_SHIFT_GATE_NATIVE\\n"); fflush(stdout);
#else
                ALERT( at_console, "HIVE_SHIFT_GATE_NATIVE\\n" );
#endif
\t\t\t}
\t\t}
\t\treturn;
\t}
'''
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('sdk',type=Path);a=p.parse_args()
    root=a.sdk.resolve()
    if subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()!=PIN:raise ValueError('Unexpected SDK revision')
    path=root/'dlls/client.cpp';text=path.read_text()
    if BLOCK not in text:
        legacy=BLOCK.replace('(FStrEq( STRING( gpGlobals->mapname ), "hive_shift_vii_story" ) || FStrEq( STRING( gpGlobals->mapname ), "hive_shift_vii_art" )))','FStrEq( STRING( gpGlobals->mapname ), "hive_shift_vii_story" ))')
        if legacy in text:
            path.write_text(text.replace(legacy,BLOCK));print('Updated Shift VII art map whitelist.');raise SystemExit(0)
        if text.count(NEEDLE)!=1:raise ValueError('First install pinned Arrival server adapter')
        path.write_text(text.replace(NEEDLE,BLOCK+NEEDLE))
    print('Local Shift VII named story gate adapter installed.')

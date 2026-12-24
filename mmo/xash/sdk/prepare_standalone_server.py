"""Optional original-data boot for the existing pinned arrival server.
Never replace the fallback's normal resource initialization.
"""
from pathlib import Path
import argparse
import subprocess
PIN='371cdf3b28998f4f3278d1eacd1b1250096324cc'
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('sdk',type=Path);args=ap.parse_args()
    sdk=args.sdk.resolve()
    if subprocess.check_output(['git','-C',str(sdk),'rev-parse','HEAD'],text=True).strip()!=PIN:
        raise ValueError('Unexpected SDK revision')
    p=sdk/'dlls/world.cpp';txt=p.read_text()
    start=txt.index('\tW_Precache();')
    end=txt.index('\n\t//\n\t// Setup light animation tables',start)
    marker='// HIVE_ORIGINAL_BOOTSTRAP_V1'
    if marker in txt and 'CVAR_SET_FLOAT("sv_footsteps",0);' in txt:
        p.write_text(txt.replace('CVAR_SET_FLOAT("sv_footsteps",0);','CVAR_SET_FLOAT("mp_footsteps",0);'))
    if marker in txt:
        txt=p.read_text().replace('FStrEq(STRING(gpGlobals->mapname),"hive_atrium_vii");','(FStrEq(STRING(gpGlobals->mapname),"hive_atrium_vii") || FStrEq(STRING(gpGlobals->mapname),"hive_tithe") || FStrEq(STRING(gpGlobals->mapname),"hive_vox") || FStrEq(STRING(gpGlobals->mapname),"hive_verdict") || FStrEq(STRING(gpGlobals->mapname),"hive_epilogue") || FStrEq(STRING(gpGlobals->mapname),"arrakis_basin"));')
        txt=txt.replace('(FStrEq(STRING(gpGlobals->mapname),"hive_atrium_vii") || FStrEq(STRING(gpGlobals->mapname),"hive_tithe"));','(FStrEq(STRING(gpGlobals->mapname),"hive_atrium_vii") || FStrEq(STRING(gpGlobals->mapname),"hive_tithe") || FStrEq(STRING(gpGlobals->mapname),"hive_vox") || FStrEq(STRING(gpGlobals->mapname),"hive_verdict") || FStrEq(STRING(gpGlobals->mapname),"hive_epilogue") || FStrEq(STRING(gpGlobals->mapname),"arrakis_basin"));')
        txt=txt.replace('(FStrEq(STRING(gpGlobals->mapname),"hive_atrium_vii") || FStrEq(STRING(gpGlobals->mapname),"hive_tithe") || FStrEq(STRING(gpGlobals->mapname),"hive_vox") || FStrEq(STRING(gpGlobals->mapname),"hive_verdict") || FStrEq(STRING(gpGlobals->mapname),"hive_epilogue"));','(FStrEq(STRING(gpGlobals->mapname),"hive_atrium_vii") || FStrEq(STRING(gpGlobals->mapname),"hive_tithe") || FStrEq(STRING(gpGlobals->mapname),"hive_vox") || FStrEq(STRING(gpGlobals->mapname),"hive_verdict") || FStrEq(STRING(gpGlobals->mapname),"hive_epilogue") || FStrEq(STRING(gpGlobals->mapname),"arrakis_basin"));')
        p.write_text(txt)
    if marker not in txt:
        original=txt[start:end]
        update='''// HIVE_ORIGINAL_BOOTSTRAP_V1
    int hiveMarkerSize=0;
    void *hiveMarker=LOAD_FILE_FOR_ME("hive_bootstrap.tag",&hiveMarkerSize);
    const bool hiveOriginal=hiveMarker && hiveMarkerSize>0 &&
        gpGlobals->maxClients==1 && !g_pGameRules->IsMultiplayer() &&
        (FStrEq(STRING(gpGlobals->mapname),"hive_atrium_vii") || FStrEq(STRING(gpGlobals->mapname),"hive_tithe") || FStrEq(STRING(gpGlobals->mapname),"hive_vox") || FStrEq(STRING(gpGlobals->mapname),"hive_verdict") || FStrEq(STRING(gpGlobals->mapname),"hive_epilogue") || FStrEq(STRING(gpGlobals->mapname),"arrakis_basin"));
    if(hiveMarker)FREE_FILE(hiveMarker);
    if(hiveOriginal){
        // No combat or borrowed resources on this map. The only required
        // Studio model is our authored player, installed before map load.
        PRECACHE_MODEL("models/player.mdl");
        CVAR_SET_FLOAT("mp_footsteps",0);
        ALERT(at_console,"HIVE_ORIGINAL_BOOTSTRAP_NATIVE\\n");
    }else{
''' + original + '\n    }\n'
        p.write_text(txt[:start]+update+txt[end:])
    # Shift VII uses the very same authored bootstrap; the normal fallback
    # resource initialization must not run on any of its three isolated maps.
    txt=p.read_text()
    end='FStrEq(STRING(gpGlobals->mapname),"arrakis_basin"));'
    if 'FStrEq(STRING(gpGlobals->mapname),"hive_shift_vii_story")' not in txt:
        if txt.count(end)!=1:raise ValueError('Unexpected original-data map allowlist')
        txt=txt.replace(end,'FStrEq(STRING(gpGlobals->mapname),"arrakis_basin") || FStrEq(STRING(gpGlobals->mapname),"hive_shift_vii_r1") || FStrEq(STRING(gpGlobals->mapname),"hive_shift_vii_story") || FStrEq(STRING(gpGlobals->mapname),"hive_movement_lab"));')
    if 'FStrEq(STRING(gpGlobals->mapname),"hive_shift_vii_art")' not in txt:
        txt=txt.replace('FStrEq(STRING(gpGlobals->mapname),"hive_shift_vii_story")','FStrEq(STRING(gpGlobals->mapname),"hive_shift_vii_story") || FStrEq(STRING(gpGlobals->mapname),"hive_shift_vii_art")')
    telemetry='ALERT(at_console,"HIVE_ORIGINAL_BOOTSTRAP_NATIVE\\n");'
    if '#if defined(__EMSCRIPTEN__)\n        printf("HIVE_ORIGINAL_BOOTSTRAP_NATIVE' not in txt:
        if txt.count(telemetry)!=1:raise ValueError('Unexpected bootstrap telemetry')
        txt=txt.replace(telemetry,'#if defined(__EMSCRIPTEN__)\n        printf("HIVE_ORIGINAL_BOOTSTRAP_NATIVE\\n"); fflush(stdout);\n#else\n        '+telemetry+'\n#endif')
    p.write_text(txt)
    print('Original-data initialization enabled for marked authored single-player maps only.')

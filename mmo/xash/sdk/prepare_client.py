"""Install the original Hive bridge into a local SDK checkout. No SDK code is vendored."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess

PIN="371cdf3b28998f4f3278d1eacd1b1250096324cc"
HERE=Path(__file__).resolve().parent
def edit(path,needle,replacement):
    s=path.read_text()
    if replacement in s:return
    if s.count(needle)!=1:raise ValueError(f"Unexpected pinned SDK source: {path.name}")
    path.write_text(s.replace(needle,replacement))
def fx_header(layout):
    fx=layout['atmosphere']; scale=layout['unitsPerMeter']
    if scale!=36 or len(fx['ventEmitters'])!=3 or len(fx['dustEmitters'])!=4 or len(fx['accentLights'])!=4:
        raise ValueError('Unexpected Atrium effects layout')
    def nums(values):
        if not all(isinstance(v,(int,float)) and math.isfinite(v) and abs(v)<8192 for v in values):raise ValueError('Invalid native effect geometry')
        return '{'+','.join(f'{v:.5f}f' for v in values)+'}'
    def xyz(v):return nums([v[0]*scale,-v[2]*scale,v[1]*scale])
    def direction(v):return nums([v[0],-v[2],v[1]])
    vents=',\n'.join('{'+xyz(v['origin'])+','+direction(v['direction'])+'}' for v in fx['ventEmitters'])
    dust=',\n'.join(xyz(v) for v in fx['dustEmitters'])
    lights=',\n'.join('{'+xyz(v['origin'])+','+f"{v['radius']*scale:.5f}f"+','+nums(v['rgb'])+'}' for v in fx['accentLights'])
    return '// Generated from original atrium-layout.json. Do not edit.\n#pragma once\nstruct AtriumVent {float origin[3],direction[3];};\nstruct AtriumAccent {float origin[3],radius,rgb[3];};\nconstexpr AtriumVent kAtriumVents[]={'+vents+'};\nconstexpr float kAtriumDust[][3]={'+dust+'};\nconstexpr AtriumAccent kAtriumAccents[]={'+lights+'};\n'

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("sdk",type=Path)
    args=parser.parse_args()
    sdk=args.sdk.resolve()
    if subprocess.check_output(["git","-C",str(sdk),"rev-parse","HEAD"],text=True).strip()!=PIN:
        raise ValueError("Unexpected hlsdk-portable revision")
    cl=sdk/"cl_dll"
    for file in ("hive_client.cpp","hive_client.h"):shutil.copyfile(HERE/file,cl/file)
    (cl/'hive_atrium_fx_layout.h').write_text(fx_header(json.loads((HERE.parent/'view/atrium-layout.json').read_text())))
    for file in ("cdll_int.cpp","entity.cpp","view.cpp","tri.cpp"):
        edit(cl/file,'#include "hud.h"','#include "hud.h"\n#include "hive_client.h"')
    edit(cl/"cdll_int.cpp",'\tEV_HookEvents();','\tEV_HookEvents();\n\tHive_Init();')
    edit(cl/"entity.cpp",'void DLLEXPORT HUD_CreateEntities( void )\n{','void DLLEXPORT HUD_CreateEntities( void )\n{\n\tHive_DrawActors();')
    edit(cl/"tri.cpp",'void DLLEXPORT HUD_DrawTransparentTriangles( void )\n{','void DLLEXPORT HUD_DrawTransparentTriangles( void )\n{\n\tHive_DrawShiftAtmosphere();')
    edit(cl/"view.cpp",'void DLLEXPORT V_CalcRefdef( struct ref_params_s *pparams )\n{','void DLLEXPORT V_CalcRefdef( struct ref_params_s *pparams )\n{\n\tHive_LabTelemetry(pparams);\n\tif (Hive_Active()) { Hive_ApplyCamera(pparams); return; }')
    edit(cl/"view.cpp",'\t\tV_CalcNormalRefdef( pparams );\n\t}\n/*','\t\tV_CalcNormalRefdef( pparams );\n\t\tHive_ApplyThirdPerson(pparams);\n\t}\n/*')
    # FWGS accumulates relative look events outside the DOM event system.
    # Gate capture at source and discard any queued delta on every closed frame.
    edit(cl/"input_xash3d.cpp",'#include "hud.h"','#include "hud.h"\n#include "hive_client.h"')
    edit(cl/"input_xash3d.cpp",'void FWGSInput::IN_ClientLookEvent( float relyaw, float relpitch )\n{','void FWGSInput::IN_ClientLookEvent( float relyaw, float relpitch )\n{\n\tif( !Hive_ArrivalLookAllowed() ) return;')
    edit(cl/"input_xash3d.cpp",'float mouse_sensitivity = gHUD.GetSensitivity()','if( !Hive_ArrivalLookAllowed() ) rel_yaw = rel_pitch = 0;\n\tfloat mouse_sensitivity = gHUD.GetSensitivity()')
    print("Hive client render bridge installed into pinned SDK checkout.")
if __name__=="__main__":main()

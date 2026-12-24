#!/usr/bin/env bash
# Reproducible offline role model build. Input is the actual captured Atelier
# style, with verified CC0 rig/motions; no generated gait curves or release.
set -euo pipefail
[[ $# == 9 ]] || { echo "Usage: $0 ROLE SNAPSHOT RIGDIR UAL1_GLTF UAL2_GLB RETARGET_ADDON TURN_BVH STUDIO_COMPILER OUTPUT" >&2; exit 2; }
role=$1; snapshot=$(realpath "$2"); rig=$(realpath "$3"); primary=$(realpath "$4")
secondary=$(realpath "$5"); addon=$(realpath "$6"); turn=$(realpath "$7"); compiler=$(realpath "$8"); output=$(realpath -m "$9")
here=$(cd "$(dirname "$0")" && pwd)
case "$role" in
 shift-guard|shift-witness|shift-ration) ;;
 *) echo "Only the three fitted roles are supported" >&2; exit 2;;
esac
[[ ! -e "$output" ]] || { echo "Refusing to overwrite role build" >&2; exit 2; }
python3 - "$snapshot" "$role" <<'PY'
import json,sys
assert json.load(open(sys.argv[1]))['style']==sys.argv[2],'wrong source role'
PY
mkdir -p "$output"
run_blender(){ local script=$1 log=$2;shift 2; blender -b -t "${HIVE_BUILD_THREADS:-2}" --python-exit-code 1 --python "$here/$script" -- "$@" >"$output/$log" 2>&1; }
run_blender rig_worker_blender.py rig.log "$snapshot" "$rig" "$primary" "$addon" "$output"
run_blender export_worker_active_clips.py clips.log "$output"
run_blender retarget_worker_turn_blender.py turn.log "$output" "$turn" "$addon"
for clip in Idle_FoldArms_Loop Yes Chest_Open Idle_No_Loop; do
 run_blender retarget_role_clip_blender.py "clip-$clip.log" "$output" "$secondary" "$addon" "$clip"
done
case "$role" in
 shift-guard)
  python3 "$here/pad_guard_uv.py" "$snapshot" "$output" >"$output/guard-padding.log"
  run_blender export_worker_parts.py parts.log --quality --guard-knee --guard-joint-cloth "$output"
  printf '%s\n' '{"idle":"UAL2_Idle_FoldArms_Loop","listen":"UAL2_Idle_FoldArms_Loop"}' >"$output/role-sequences.json"
  ;;
 shift-witness)
  run_blender export_worker_parts.py parts.log --quality --trader-occlusion --trader-occlusion-v2 "$output"
  printf '%s\n' '{"listen":"UAL2_Idle_No_Loop"}' >"$output/role-sequences.json"
  ;;
 shift-ration)
  run_blender export_worker_parts.py parts.log --quality --trader-occlusion --trader-occlusion-v2 "$output"
  printf '%s\n' '{"work":"UAL2_Chest_Open"}' >"$output/role-sequences.json"
  ;;
esac
python3 "$here/compile_worker_weighted.py" "$output" "$compiler" --parts >"$output/compile-summary.log"
python3 - "$output" <<'PY'
import json,sys,pathlib
root=pathlib.Path(sys.argv[1]);r=json.loads((root/'compile-report.json').read_text())
assert r['status']=='pass' and r['bones']==53 and len(r['sequences'])==17
print('Role compile pass',r['mdlSha256'],r['bones'],r['bodyParts'])
PY

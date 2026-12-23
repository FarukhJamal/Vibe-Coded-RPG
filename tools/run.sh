#!/bin/bash
# Pipeline runner (Git Bash, from the repository root):
#   bash tools/run.sh textures
#   bash tools/run.sh blender <script.py> [args]
#   bash tools/run.sh unity <Class.Method>
UNITY="/d/Unity/Hub/Editor/6000.3.12f1/Editor/Unity.exe"
BLENDER="/d/Blender/blender.exe"
ROOT="$(pwd -W)"
mkdir -p Logs
case "$1" in
  textures) python tools/textures/gen_textures.py && python tools/textures/gen_faces.py && python tools/textures/gen_banner_icon.py ;;
  blender)
    s="$2"; shift 2
    "$BLENDER" --background --factory-startup --python-exit-code 1 --python "tools/blender/$s" -- "$@" > Logs/blender.log 2>&1
    code=$?; grep -E "^EB|Error|Traceback|File \"" Logs/blender.log | tail -40; echo "blender exit $code" ;;
  unity)
    "$UNITY" -batchmode -quit -projectPath "$ROOT/EclipsedBloodlines" -executeMethod "EclipsedBloodlines.EditorTools.$2" -logFile "$ROOT/Logs/unity.log"
    code=$?; grep -E "\[EB\]|error CS|Shader error|Exception:|Aborting|Scripts have compiler errors" Logs/unity.log | sort -u | cut -c1-260 | head -50; echo "unity exit $code" ;;
  play)
    export EB_ARGS="$3"
    export EB_TRACE="$ROOT/Logs/trace.log"; rm -f Logs/trace.log
    timeout ${EB_TIMEOUT:-560} "$UNITY" -batchmode -projectPath "$ROOT/EclipsedBloodlines" -executeMethod "EclipsedBloodlines.EditorTools.PlayRunner.$2" -logFile "$ROOT/Logs/play.log"
    code=$?; test -s Logs/trace.log && cat Logs/trace.log | awk '!s[$0]++' | cut -c1-400 | head -${4:-60}; grep -E "error CS|Shader error|Aborting" Logs/play.log | awk '!s[$0]++' | cut -c1-260 | head -${4:-60}; echo "play exit $code" ;;
  *) echo "usage: run.sh textures|blender|unity" ;;
esac

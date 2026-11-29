#!/bin/sh
# 한글 경로를 피해 스크립트를 임시 폴더로 복사한 뒤 블렌더 헤드리스로 돌린다.
# 사용: sh run.sh <스크립트.py> [스크립트에 넘길 인자...]
# 작업 폴더: %TEMP%\claude\roomwork (원본 사본 room_src.blend 가 거기 있어야 한다)
HERE="$(cd "$(dirname "$0")" && pwd)"
W=/c/Users/scysc/AppData/Local/Temp/claude/roomwork
mkdir -p "$W/scripts" "$W/out"
cp "$HERE"/*.py "$W/scripts/"
S="$1"
shift
cd "$W" && "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python-exit-code 3 -P "scripts/$S" -- "$@" 2>&1 | grep -v "Read blend\|^Blender quit\|Fra:\|Saved:\|Time:\|^Blender 5\|^$" | tail -${TAILN:-40}

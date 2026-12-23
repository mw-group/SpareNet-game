#!/bin/sh
# Renders hills one after the other, each waiting for its turn on this Mac: sh blender/all.sh "1 2 3" [--quick]
cd "$(dirname "$0")/.." || exit 1
for n in $1; do node ../art-tool/heavy.mjs /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/hill.py -- "$n" $2; done

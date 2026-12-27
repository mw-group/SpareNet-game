cd ${0:A:h}; while [ $(pgrep -f "Blender.*-b" | wc -l) -gt 1 ]; do sleep 2; done
perl -e 'alarm 150; exec @ARGV' /Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 -P strip.py 2>&1 | grep -E "rror|line " | cut -c1-400

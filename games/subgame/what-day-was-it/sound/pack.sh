# zsh sound/pack.sh   computes all sounds and turns the two tunes into small MP3 files.
cd $(dirname $0)/..
W=${TMPDIR:-/tmp}/what-day-sound; mkdir -p $W/bgm $W/sfx assets/bgm assets/sfx
python3 sound/make.py $W || exit 1
cp $W/sfx/*.wav assets/sfx/
for f in $W/bgm/*.wav; do /opt/homebrew/bin/lame --quiet -m m --resample 32 -b 56 -q 0 $f assets/bgm/$(basename $f .wav).mp3; done
du -sh assets/bgm assets/sfx

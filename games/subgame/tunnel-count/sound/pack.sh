# zsh sound/pack.sh   computes all sounds, turns the songs into small MP3 files and measures where each song begins after the engine's trimming.
cd $(dirname $0)/..
W=${TMPDIR:-/tmp}/tunnel-count-sound; mkdir -p $W/bgm $W/sfx assets/bgm assets/sfx
rm -f $W/bgm/*.back.wav
python3 sound/make.py $W || exit 1
cp $W/sfx/*.wav assets/sfx/
for f in $W/bgm/*.wav; do /opt/homebrew/bin/lame --quiet -m m --resample 32 -b 48 -q 0 $f assets/bgm/$(basename $f .wav).mp3; /opt/homebrew/bin/ffmpeg -v error -y -i assets/bgm/$(basename $f .wav).mp3 -ar 48000 -ac 1 $W/bgm/$(basename $f .wav).back.wav; done
python3 sound/begin.py $W/bgm
du -sh assets/bgm assets/sfx

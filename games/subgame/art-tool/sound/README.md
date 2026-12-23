# 声音工坊

曲子和音效都由程序算出来：不用录音素材，不下载，不用任何服务。

- `instruments.mjs`：乐器。拨弦（shamisen 三味线、koto 筝、lute 低音琵琶）、鼓（odaiko、nagado、shime、rim 鼓边、roll 滚奏）、clappers 拍子木、kane 手锣、gong 大锣、bowl 磬、glass 风铃、kalimba 拇指琴、piano 钢琴、flute 竹笛、strings / stab 弦乐、reeds 笙。
- `studio.mjs`：乐谱写法（写在文件开头）、房间混响、压缩、限幅、响度测量、写 WAV / MP3。
- `check.mjs`：量每件乐器的音准、起音和衰减。改了乐器以后运行一次。

样板是 `../../hyakki/make-sounds.mjs`。做法：

1. 每个游戏定一个主音和音阶（`root`、`scale`），曲子和音效都用它。
2. `studio.piece` 写循环的曲子，超出结尾的余音会接到开头，所以没有接缝；`studio.effect` 写音效。
3. 同一秒响很多次的音效要短、轻、不亮；重要的才响亮。曲子约 -18 LUFS，游戏里用 0.45 左右的音量播放。
4. 运行后看印出来的数字：peak 低于 -1 dB，`>8k` 低于 -20 dB。`RUBS=1` 会列出相差半音又一起响得较久的音。
5. 曲子和一秒以上的音效存成 MP3（约 10 KB 一秒），短音效存成 WAV。Chrome 和 macOS 的解码器读出来的长度与原曲一样，循环处不会多出空白。

从 WAV 换成 MP3 时，`.work/<游戏>/project/assets/resources/sfx` 里会留下旧文件，同名的旧声音可能被读到，要先删掉。

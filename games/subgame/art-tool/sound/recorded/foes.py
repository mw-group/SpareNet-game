"""Which recordings every foe is heard with: its feet, its drawing back, its blow, being hit, going down; and at which moment of which move.

    python3 foes.py            writes FOES.md, the table; foemoves.json (moves, moments, today's sounds) comes from the game's own numbers
    python3 foes.py mix <out>  mixes one of each, to measure whether heavy ones come out heavy

A layer is `pool decibels speed seconds`, a `~` in front of the pool: no blow but a swell. How heavy a foe is decides the rest for all of them alike (HEAVY)."""
import json, os, sys, zlib
import numpy as np
import mix, ground as g
from mix import Mix, cut, eq, high, low, out, shaped, SR

HERE = os.path.dirname(os.path.abspath(__file__))
# name -> what it is, recordings
POOL = {
    'boot': ('皮靴', mix.BOOT), 'stone': ('硬底踩石头', mix.STONE), 'tile': ('踩石板', mix.TILE), 'grit': ('石头上的沙粒', mix.GRIT), 'dirt': ('踩厚土', mix.DIRT), 'mud': ('踩泥', mix.MUD), 'scrape': ('鞋底拖过硬地', mix.SCRAPE), 'stair': ('木楼梯', g.STAIR), 'hollow': ('敲空心木板', g.HOLLOW), 'iron': ('铁楼梯', g.IRON), 'plate': ('敲空心铁', g.PLATE),
    'clang': ('木头敲铁', g.CLANG), 'gong': ('木头敲大铁板', g.at('R19-46*.wav', 6.4, 8.3, 9.97, 11.37, 15.03, 17.37, 18.8)), 'bag': ('沙袋砸木地板', mix.BAG), 'thump': ('闷拳', mix.THUMP), 'slap': ('湿毛巾打在身上', mix.SLAP), 'towel': ('湿毛巾砸地', mix.CLOTHHIT), 'whack': ('硬物敲击', mix.WHACK), 'plank': ('木头断裂、撞击', mix.PLANK), 'board': ('铁器砍木头', mix.BOARD),
    'cloth': ('抖厚布', g.CLOTH), 'canvas': ('帆布袋', g.CANVAS), 'rustle': ('衣服摩擦', mix.RUSTLE), 'leather': ('皮革挤压', mix.LEATHER), 'buckle': ('皮带扣、铁锁', mix.BUCKLE), 'whoosh': ('挥剑的风', mix.WHOOSH), 'large': ('挥大剑的风', mix.LARGE), 'whip': ('甩鞭的风', mix.WHIP), 'slice': ('剑刺、剑刮', mix.SLICE), 'clash': ('铁碰铁', mix.CLASH), 'ring': ('单下剑响', mix.RING), 'great': ('大剑砸铁', mix.GREAT),
    'junk': ('挪动木头东西', g.JUNK), 'rattle': ('一身铁件晃', g.RATTLE), 'paper': ('揉纸', g.PAPER), 'straw': ('干草、刷子', g.STRAW), 'leaves': ('干叶子', g.LEAVES), 'splash': ('蹚水', g.SPLASH), 'break': ('东西砸石墙碎开', g.BREAK), 'twig': ('折树枝', g.at('R27-14*.wav', 0.33, 1.52, 3.83, 6.22, 9.38, 11.4, 13.95, 17.3, 19.8, 21.4, 24.3, 27.13)),
    'shovel': ('铁锹', g.at('R17-56*.wav', 2.45, 6.24, 13.0, 17.33, 24.52, 27.87)), 'chain': ('拖铁链', g.at('R16-33*.wav', 2.0, 3.5, 5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 17.0)), 'drag': ('大东西拖过地', g.at('R10-52*.wav', 4.0, 9.0, 14.0, 19.0, 24.0, 29.0, 34.0, 39.0)), 'dragwood': ('大木头拖过木地板', g.at('R26-07*.wav', 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0)),
    'groan': ('大木船吱嘎', g.at('R28-03*.wav', 4.0, 12.0, 20.0, 28.0, 36.0, 44.0, 52.0, 60.0)), 'creak': ('木地板吱嘎', g.at('R29-31*.wav', 1.5, 3.5, 5.5, 7.5, 9.5)), 'squeak': ('大铁件吱嘎', g.at('R16-30*.wav', 1.0, 2.5, 4.0, 5.5)), 'debris': ('碎石土块落下', mix.D2['debris']), 'rock': ('大石头砸石头', g.at('ROCKCrsh*.wav', 0.5)), 'rip': ('撕纸', ['paper_ripped_-_1.mp3']), 'drop': ('水滴', g.DROPS),
}
# How heavy it is, one to five: speed of every recording, seconds the blow of its feet keeps on, the ground's answer below 120 Hz and the bits that fall afterwards (decibels), how loud beside a step of his (decibels), how far it is heard (metres).
HEAVY = {1: (1.12, 0.05, None, None, -5, 12), 2: (1.0, 0.08, None, None, 0, 18), 3: (0.88, 0.12, -12, None, 2, 24), 4: (0.75, 0.18, -5, -20, 5, 34), 5: (0.6, 0.3, 0, -12, 9, 60)}
# id: name, how heavy, metres from step to step, then feet, drawing back, blow, being hit, going down. `cue`: today's sound names that need something else than the row says.
F = {
    'tethered': ('拴脚的', 1, 1.3, '~rustle 0 1 .3', '~leather 0 .8 .5, ~chain -10 1 .5, ~whoosh -8 .7 .5', 'rock 0 .9 .8, tile -4 .8 .3, debris -12 1 .5', 'canvas 0 1.1 .3, ~rustle -8 1 .3', 'cloth 0 1.1 .4, rock -8 1 .6, ~leather -12 .9 .4', {'tied-drag': '~drag 0 1.2 .6, ~leather -8 .9 .5'}, '人轻，石头重：身子只有布声，石头落地用 4 级'),
    'leadback': ('背铅的', 4, 0.95, 'boot 0 .8 .3, tile -3 .7 .3, ~leather -14 .7 .4', '~leather 0 .65 .7, ~drag -6 .8 .7, plate -14 .5 .3', 'bag 0 .8 .7, tile -3 .6 .4, plate -6 .45 .4, debris -14 .8 .6', 'plate 0 .5 .3, canvas -3 .8 .3', 'bag 0 .7 .9, plate -4 .4 .5, tile -6 .6 .4, debris -10 .8 .9', {}, '铅是死的：铁声压到 1 千赫以下，不许响'),
    'hookarm': ('钩秤的', 2, 1.3, 'boot 0 1 .3, ~rattle -14 1 .2', '~chain 0 1.1 .6, squeak -8 1.2 .4', '~whip 0 .9 .4, clash -8 1 .3', 'canvas 0 1 .3, buckle -8 .9 .2', 'towel 0 .95 .4, ring -8 .8 .7, ~chain -8 1 .6', {'hook-throw': '~whip 0 .8 .5, ~chain -5 1.2 .5'}, ''),
    'swallower': ('吞砝码的', 5, 1.7, 'bag 0 .6 .7, tile -6 .5 .5, plate -12 .4 .4', '~canvas 0 .5 1, ~leather -4 .5 1, ~plate -14 .4 .5', 'bag 0 .5 1.1, rock -4 .6 1, plate -6 .4 .6', 'canvas 0 .6 .5, plate -6 .5 .4', 'bag 0 .5 1.2, plate -4 .4 .8, junk -8 .7 .8, debris -8 .7 1', {'gate-spill': 'plate 0 .8 .4, clang -4 .8 .5, junk -8 .8 .5', 'gate-swipe': '~large 0 .6 .8, cloth -5 .7 .5', 'slap': '~large 0 .7 .6, slap -4 .7 .3', 'swoop-windup': '~cloth 0 .6 .9, ~large -6 .5 .8', 'billow-windup': '~cloth 0 .55 1', 'slap-windup': '~cloth 0 .7 .6'}, '越吐越轻：第二段起每一级降一格（5、4、2），飘着时没有脚步，只有布'),
    'shutin': ('关着门的', 4, 0.55, 'stair 0 .7 .35, ~dragwood -6 .8 .4', '~creak 0 .8 .8, ~groan -6 1 .8', 'plank 0 .75 .5, hollow -2 .6 .4, bag -4 .8 .5', 'hollow 0 .75 .3, board -5 .8 .3', 'plank 0 .6 .8, bag -2 .6 .9, junk -5 .8 .8', {'shut-closes': 'hollow 0 .7 .4, plank -4 .8 .4', 'shut-whirls': '~dragwood 0 1 .7, ~groan -5 1.1 .7'}, '一只大衣柜：脚是柜脚，挨打是木板'),
    'catcher': ('接人的', 3, 1.3, 'boot 0 .9 .3, ~rustle -8 .9 .3', '~cloth 0 .8 .8, ~leather -8 .8 .6', '~large 0 .85 .5, towel -3 .9 .3', 'canvas 0 .9 .3, slap -8 .9 .2', 'bag 0 .9 .7, cloth -5 .9 .5', {}, ''),
    'rummager': ('翻东西的', 1, 0.9, 'dirt 0 1.2 .2, ~canvas -8 1.2 .2', '~junk 0 1.2 .4, ~rattle -8 1 .4', 'junk 0 1.1 .3, clang -10 1.3 .3', 'canvas 0 1.2 .25', 'towel 0 1.15 .3, junk -2 1.1 .6, rattle -10 1.1 .4', {'rummage-spills': 'junk 0 1 .6, junk -3 1.2 .6, clang -8 1.2 .5'}, ''),
    'household': ('一家子', 5, 1.3, 'stair 0 .55 .5, bag -2 .6 .6, hollow -5 .5 .4', '~groan 0 .7 1.2, ~dragwood -5 .7 1', 'plank 0 .55 .8, bag 0 .5 1, stair -5 .5 .5', 'plank 0 .7 .4, hollow -4 .6 .3', 'plank 0 .5 1, bag -2 .5 1, junk -3 .7 1, debris -8 .8 1', {'ring-swings': '~large 0 .55 .9, ~groan -8 1 .8', 'house-door': '~creak 0 .6 1.1', 'count-missing': '~dragwood 0 1.1 .5'}, '六条腿数得清：第七下没有声音'),
    'leaner': ('顶着的', 3, 1.3, 'boot 0 .85 .3, ~scrape -8 .8 .3', '~scrape 0 .7 .5, ~leather -5 .7 .6', 'bag 0 .85 .5, ~scrape -5 .8 .5', 'canvas 0 .85 .3', 'bag 0 .8 .8, tile -8 .8 .3', {'lean-wall': 'bag 0 .75 .7, tile -3 .6 .4, debris -8 .9 .7'}, ''),
    'recarver': ('改零的', 2, 1.3, 'boot 0 1.05 .25, ~chain -18 1.3 .2', '~slice 0 .9 .5, ~rustle -8 1 .4', 'clash 0 .95 .3, tile -3 1 .3, debris -12 1.2 .4', 'canvas 0 1 .3, buckle -9 1 .2', 'towel 0 1 .4, clash -7 .9 .4', {'carve-line': '~slice 0 .7 1.2', 'carve-rope': '~leather 0 1 .5, ~whip -6 .8 .4'}, ''),
    'caller': ('报数的', 1, 0, '', '~cloth 0 1 .5', 'gong 0 1.2 1', 'canvas 0 1.1 .3', 'towel 0 1.1 .4, ~rustle -6 1 .5', {}, '不走路；没有人声，报数是一下铁'),
    'straightener': ('扶正的', 5, 1.5, 'rock 0 .6 .7, plate -4 .45 .5, bag -4 .6 .6', '~squeak 0 .6 1.1, ~drag -5 .6 1', 'gong 0 .6 1.4, rock -2 .55 1, bag -4 .5 .9', 'gong 0 .85 .5, plate -4 .6 .4', 'gong 0 .5 2, bag -2 .5 1.1, rock -4 .5 1, debris -8 .7 1.1', {'ruler-line': '~slice 0 .5 1.4, ~drag -8 .8 1.2', 'ruler-sweeps': '~large 0 .5 1', 'ruler-counts': 'clang 0 .7 .8'}, '身子是铁尺：每一步先是石头，后是一声低铁'),
    'striker': ('对锤的', 3, 1.3, 'boot 0 .88 .3, ~rattle -14 .9 .3', '~leather 0 .75 .6, ~rustle -4 .8 .5', 'great 0 .8 .9, bag -4 .8 .5', 'canvas 0 .88 .3, buckle -8 .8 .2', 'bag 0 .8 .8, great -10 .8 .8', {'strike-high': 'clash 0 1 .5, great -4 1.05 .8', 'strike-low': 'great 0 .68 1, bag -3 .75 .6', 'strike-ring': 'great 0 .75 1.6, gong -4 .9 1.4'}, '两个人靠高低分：高的 1.05 倍，低的 0.68 倍'),
    'ladler': ('舀铅的', 3, 0.95, 'boot 0 .9 .3, ~leather -10 .8 .3', '~chain 0 .8 .7, ~squeak -8 .9 .6', '~splash 0 .55 .8, plate -6 .5 .4', 'canvas 0 .9 .3', 'bag 0 .85 .8, clang -6 .7 .9', {'ladle-strikes': 'clang 0 .7 .7, tile -4 .8 .3'}, '铅的泼水声：蹚水放慢到一半，去掉高音'),
    'miscast': ('不成形的', 3, 0.85, 'plate 0 .6 .3, towel -3 .8 .3', '~squeak 0 .8 .6, ~plate -6 .5 .5', 'plate 0 .5 .4, bag -2 .8 .6', 'plate 0 .7 .35, junk -7 .9 .4', 'plate 0 .5 .5, junk -2 .8 .8, clang -9 .7 .7', {}, '三种样子分三级：矮的 2、高的 4、长的 3'),
    'trimmer': ('修边的', 1, 1.3, 'boot 0 1.15 .22, grit -8 1.1 .1', '~slice 0 1.2 .4', 'clash 0 1.25 .25, slice -4 1.2 .3', 'canvas 0 1.15 .25', 'towel 0 1.1 .4, ring -8 1.2 .6', {}, ''),
    'weigher': ('收早秤的', 3, 1.0, 'boot 0 .9 .3, ~chain -9 1 .3', '~chain 0 .8 .8, ~squeak -5 .8 .7', 'clang 0 .7 .8, tile -4 .7 .4', 'clang 0 1 .4, canvas -3 .9 .3', 'bag 0 .85 .8, clang -3 .7 1.1, ~chain -5 .9 .9', {'weigh-lands-pan': 'clang 0 .75 .9, tile -6 .8 .3', 'weigh-lands-weight': 'bag 0 .75 .7, tile -2 .6 .4, plate -6 .5 .4', 'weigh-sweeps': '~large 0 .8 .6, ~chain -6 1 .6'}, ''),
    'underfloor': ('压在底下的', 2, 1.3, '~dragwood 0 1.1 .4', '~creak 0 1 .7, ~scrape -8 1 .4', 'board 0 1 .3, hollow -3 .9 .3', 'hollow 0 1 .3', 'plank 0 .95 .5, stair -5 .9 .4', {}, '人在板子下面：都从木板里透出来，4 千赫以上减 8 分贝'),
    'hungout': ('晾着的', 1, 1.0, '~rustle 0 1.1 .4', '~cloth 0 1.1 .7', '~whip 0 1.1 .3, cloth -2 1.2 .3', 'cloth 0 1.2 .3', '~cloth 0 1 .8, ~rustle -4 1 .6', {}, '只有布，没有身子：谁都比它重'),
    'paving': ('垫着的', 4, 0.7, 'rock 0 .75 .5, ~drag -5 .8 .5', '~drag 0 .65 1, debris -8 .9 .6', 'rock 0 .6 .9, bag -3 .7 .7, debris -8 .8 .8', 'tile 0 .7 .3, clash -8 .9 .2', 'rock 0 .55 1.1, bag -4 .6 .9, debris -5 .8 1', {}, '背着一块铺路石'),
    'turntaker': ('轮着背的', 4, 0.7, 'boot 0 .8 .3, bag -7 .9 .4', '~leather 0 .7 .7, ~cloth -5 .7 .6', 'bag 0 .75 .7, canvas -3 .8 .3', 'canvas 0 .8 .3, thump -4 .8 .3', 'bag 0 .7 .9, bag -4 .85 .8, tile -8 .8 .3', {'turn-sweeps': '~large 0 .8 .6, ~cloth -6 .8 .5'}, '两个人的重：一步两下，隔 0.09 秒；分开以后各降到 2 级'),
    'sunk': ('陷着的', 2, 1.4, '~splash 0 .55 .6', '~splash 0 .5 .7, ~leather -6 .7 .5', 'slap 0 .8 .3, ~splash -4 .6 .5', 'towel 0 .9 .3', '~splash 0 .45 1, plate -8 .5 .4', {}, '在铅里：蹚水放慢到一半，2 千赫以上去掉'),
    'allbearer': ('替众人背的', 5, 1.4, 'bag 0 .55 .8, rock -3 .6 .8, ~leather -12 .5 .6', '~leather 0 .5 1.1, ~drag -3 .55 1.1, ~groan -8 .7 1', 'bag 0 .45 1.3, rock -1 .5 1.1, debris -6 .7 1.1', 'thump 0 .7 .4, canvas -2 .65 .4, tile -8 .7 .3', 'bag 0 .45 1.4, rock -2 .45 1.2, plank -5 .5 1, debris -4 .6 1.2', {'bear-sways': '~large 0 .5 1, ~leather -6 .5 .9', 'bear-sheds': 'junk 0 .7 .8, rock -4 .8 .7', 'bear-rams': 'bag 0 .5 1.1, ~drag -2 .6 1', 'floor-goes': 'plank 0 .5 1.2, rock -2 .5 1.1, debris -3 .7 1.2'}, '全作最重：三段里每段速度再降 6%，步子越来越慢越沉'),
    'inverted': ('倒着走的', 1, 0.7, 'stair 0 1.15 .2, ~scrape -8 1.2 .2', '~scrape 0 1.1 .5, ~rustle -4 1 .4', 'towel 0 1 .4, tile -5 1 .3', 'canvas 0 1.1 .3', 'towel 0 1 .4, ~rustle -6 1 .4', {}, '在天花板上：声音从上面来，4 千赫以上减 4 分贝'),
    'sweeper': ('打扫的', 3, 0.95, 'boot 0 .92 .3, ~straw -10 .8 .4', '~dragwood 0 .9 .8, ~straw -4 .8 .7', '~straw 0 .7 .9, ~dragwood -4 .8 .9', 'canvas 0 .9 .3, hollow -8 .9 .3', 'bag 0 .85 .8, plank -5 .8 .6', {}, ''),
    'knotter': ('打结的', 2, 0.6, 'boot 0 1.05 .22, ~leather -10 1 .3', '~leather 0 .9 .8, ~whip -7 .6 .6', '~whip 0 .8 .5, ~leather -6 1 .4', 'canvas 0 1.05 .3', 'towel 0 1 .4, ~leather -4 .9 .6', {}, '绳子是皮革挤压加布'),
    'gatherer': ('收绳的', 5, 0, '', '~groan 0 .7 1.2, ~leather -3 .55 1.1, ~squeak -8 .6 1', '~large 0 .5 .9, bag -1 .5 1, ~leather -5 .6 .8', 'canvas 0 .65 .4, thump -3 .7 .4', 'bag 0 .5 1.2, plank -3 .5 1, ~leather -3 .5 1.1, debris -8 .7 1', {'gather-throws': '~whip 0 .6 .7, ~leather -5 .7 .6', 'gather-lashes': 'whip 0 .6 .6, slap -3 .6 .4', 'gather-reels': '~squeak 0 .7 1.1, ~groan -4 .9 1.1', 'gather-spools': '~chain 0 .6 1, bag -5 .6 .8'}, '不走路，坐在绞盘上'),
    'listener': ('贴着听的', 3, 0, '', '~drag 0 .85 .7, ~squeak -8 .9 .5', 'gong 0 .8 1.2, plate -4 .7 .4', 'plate 0 .8 .3, canvas -3 .9 .3', 'bag 0 .85 .8, plate -5 .6 .5', {'rust-runs': '~scrape 0 .8 .8, ~rattle -8 .8 .6', 'rust-leaps': 'break 0 .9 .5, plate -5 .8 .4'}, '不走路；声音从铁里来'),
    'linked': ('一个拉一个的', 3, 0, '', '~leather 0 .8 .8, ~cloth -5 .85 .7', 'slap 0 .85 .3, bag -5 .9 .5', 'canvas 0 .9 .3', 'cloth 0 .85 .6, bag -4 .85 .8', {}, '四个人吊着，不走路'),
    'linked-one': ('落单的一个', 1, 1.3, 'boot 0 1.1 .22, ~scrape -5 1.1 .3', '~rustle 0 1 .5', 'slap 0 1.05 .25', 'canvas 0 1.1 .3', 'towel 0 1.1 .4', {}, ''),
    'scraper': ('刮锈的', 2, 0.9, 'iron 0 1 .3, ~canvas -10 1 .3', '~scrape 0 1 .5, ~slice -6 .9 .5', '~slice 0 .8 .4, ~scrape -3 1.1 .4', 'canvas 0 1 .3', 'towel 0 .95 .4, plate -6 .8 .4, ~straw -8 .8 .6', {'scrape-planes': '~slice 0 .65 .6, plate -4 .7 .4', 'powder-flies': '~straw 0 .8 .6', 'sack-bursts': 'canvas 0 .8 .4, ~straw -2 .7 .8'}, '走在铁上'),
    'unsettled': ('躺不住的', 1, 0.6, 'dirt 0 1.15 .22, ~leaves -8 1 .3', '~leaves 0 .9 .5, ~rustle -4 1 .4', 'canvas 0 1.1 .3, ~leaves -6 1 .4', 'canvas 0 1.15 .3', '~leaves 0 .9 .8, canvas -5 1 .4', {}, '倒下没有响声：沉不下去'),
    'planted': ('栽下去的', 4, 0, '', '~leaves 0 .7 1.1, ~leather -5 .6 .9', 'dirt 0 .7 .4, bag -2 .75 .7, ~leaves -5 .8 .8', 'dirt 0 .75 .3, canvas -3 .8 .3', 'bag 0 .65 .9, dirt -3 .6 .5, ~leaves -5 .7 1', {}, '不走路，半身在土里'),
    'copyist': ('抄写的', 2, 0.75, 'boot 0 1 .25, ~paper -9 1 .3', '~paper 0 .9 .6, ~rustle -6 1 .4', '~straw 0 .9 .5, ~paper -4 .9 .4', '~paper 0 .9 .3, canvas -3 1 .3', 'towel 0 1 .4, ~paper -1 .85 .8, ~leaves -10 .9 .6', {'copy-line': '~splash 0 .8 .5, ~straw -4 .8 .6'}, '笔是刷子，头是一叠纸'),
    'shadow': ('秤上的影子', 2, 0, '', '~whoosh 0 .7 .4', '~whoosh 0 .9 .4', '~cloth 0 1 .3', '', {}, '他自己：没有脚步，倒下以后全静'),
}
F['copyist-still'] = F['copyist']


# The heavy ones have to be heard out of a phone too, which plays nothing below 300 Hz.
SMALL = ((60, -2), (250, 0), (800, 5), (2500, 9), (12000, 8))


def layers(s): return [(q.lstrip('~'), q[0] == '~', float(d), float(r), float(t)) for q, d, r, t in (x.split() for x in s.split(', ') if x)] if s else []


def build(name, recipe, heavy, kind, folder, seed=0):
    """One sound out of a row. The feet and what falls get the ground's answer of its weight; everything is played as slowly as the weight says."""
    r = np.random.default_rng(zlib.crc32(name.encode()) + seed); speed, keep, deep, bits, loud, _ = HEAVY[heavy]; mix.one(name); m = Mix(2.6); put = kind in ('feet', 'blow', 'falls')
    for pool, rub, d, rate, long in layers(recipe):
        things = POOL[pool][1]; src = things[int(r.integers(len(things)))]
        if kind == 'up' and rub:   # drawing back: swells towards the blow and stops short of it, no knock at its beginning
            pat, t = src if isinstance(src, tuple) else (src, None); x = cut(pat, t, long=long, rate=max(0.4, rate) * r.uniform(0.97, 1.03), quiet=g.QUIET.get(pat) if t is not None else None, hit=False, fade=0.2); x *= np.linspace(0.02, 1, len(x)) ** 0.8; m.put(0, x / (np.abs(x).max() + 1e-9), d); continue
        x = g.grain(src, 'h', long, max(0.4, rate) * r.uniform(0.97, 1.03), g.FLAT, r, rub=rub, dies=None if rub else max(keep, long * 0.45)); m.put(0.02 if not rub else 0, x, d, 0, 0)
    if put and deep is not None: m.put(0.02, low(g.grain(mix.THUMP[int(r.integers(len(mix.THUMP)))], 'h', 0.35 + keep, speed * 0.8, g.FLAT, r, dies=keep), 160), deep)
    if put and bits is not None: m.put(0.1, high(g.grain(mix.D2['debris'][int(r.integers(9))], 'h', 0.5 + keep, 0.9, g.FLAT, r, rub=1), 500), bits)
    mix.OUT = folder; out(name, m, 'court', -14 if heavy < 5 else -10, {'feet': -27, 'up': -22, 'blow': -14, 'hurt': -17, 'falls': -14}[kind] + (loud if kind == 'feet' else loud / 2 if kind != 'up' else 0), 1.5, SMALL if heavy > 3 else ())


def words(s, heavy):
    o = []
    for pool, rub, d, rate, long in layers(s): o.append(POOL[pool][0] + ('（擦）' if rub else '') + (f' {rate:g} 倍速' if rate != 1 else '') + (f' {d:g}' if d else ''))
    return '＋'.join(o) or '没有'


def table():
    M = json.load(open(os.path.join(HERE, 'foemoves.json'))); o = ['# 每只怪用哪段录音，在哪一刻响', '', '这张表由 `foes.py` 写出来，不要手改。只是备料：没有一样进了游戏。招式和时刻取自游戏自己的数字（`content/foes.ts`、`sound/ear.ts`），时刻从出招那一刻算起，单位秒。', '',
        '读法：“木头断裂 0.6 倍速 -4”是这一层放慢到 0.6 倍、比第一层轻 4 分贝；“擦”是一阵摩擦，不是一下。每一层都从那一组录音里轮着取，所以同一只怪不会两次一样。', '', '## 重，怎么听得出来', '', '同一条规矩管所有的怪，分五级。重的不是响一点，是慢、低、拖得长，地面也要答一声。', '', '| 级 | 放慢到 | 一下拖多久 | 地面的低音（120 赫兹以下） | 落下的碎屑 | 脚步比主角的 | 多远听得见 | 谁 |', '|---|---|---|---|---|---|---|---|']
    for h, (sp, keep, deep, bits, loud, far) in HEAVY.items(): o.append(f'| {h} | {sp} 倍 | {keep} 秒 | {"没有" if deep is None else f"{deep} 分贝"} | {"没有" if bits is None else f"{bits} 分贝"} | {loud:+d} 分贝 | {far} 米 | {"、".join(v[0] for k, v in F.items() if v[1] == h and k != "copyist-still")} |')
    o += ['', '## 一只一只', '']
    for k, (name, heavy, far, feet, up, blow, hurt, falls, cue, note) in F.items():
        if k == 'copyist-still': continue
        q = M[k]; o += [f'### {name} `{k}`　{heavy} 级', '']; note and o.append(note + '。\n')
        o += ['| | 录音 | 什么时候 |', '|---|---|---|', f'| 脚步 | {words(feet, heavy)} | {f"每走 {far} 米一下，脚落地那一刻" if feet else "不走路" if not feet and k != "shadow" else "没有"} |', f'| 起手 | {words(up, heavy)} | 见下 |', f'| 落下 | {words(blow, heavy)} | 见下 |', f'| 挨打 | {words(hurt, heavy)} | 刀碰到它那一刻，垫在主角武器的声音下面，轻 4 分贝 |', f'| 倒下 | {words(falls, heavy)} | 血到 0 那一刻 |', '', '| 招 | 打到人 | 起手响在 | 落下响在 | 另外用 |', '|---|---|---|---|---|']
        for mv, a in q['moves'].items():
            hit = a['hit']; ups, downs, other = [], [], []
            for c in a['cues']:
                n, before = c[0], c[1]; t = 0 if before == 9 else max(0, round(hit - before, 2)); early = before == 9 or before >= 0.25; (ups if early else downs).append(f'{t:g}'); n in cue and other.append(f'{t:g} 秒：{words(cue[n], heavy)}')
            if hit > 90 or (not a['cues'] and '.' in mv): continue
            o.append(f'| `{mv}`{"（重）" if a["damage"] >= 34 else ""} | {hit:g} | {"、".join(dict.fromkeys(ups)) or "—"} | {"、".join(dict.fromkeys(downs)) or "—"} | {"；".join(dict.fromkeys(other))} |')
        o.append('')
    o += ['## 录音从哪里来', '', '每一段的网页、作者和许可都在 `sources.json`，全部是 CC0。', '', '| 名字 | 文件 | 段数 |', '|---|---|---|']
    for k, (n, l) in POOL.items(): o.append(f'| {n} | {"、".join(dict.fromkeys(os.path.basename(mix.whole(x[0] if isinstance(x, tuple) else x)[1]) for x in l[:40]))[:300]} | {len(l)} |')
    open(os.path.join(HERE, 'FOES.md'), 'w').write('\n'.join(o) + '\n'); print(len(o), 'lines'); missing = set(M) - set(F); assert not missing, missing


if __name__ == '__main__':
    if sys.argv[1:2] == ['mix']:
        for k, v in F.items():
            if k == 'copyist-still': continue
            for kind, s in zip(('feet', 'up', 'blow', 'hurt', 'falls'), v[3:8]):
                if s: build(f'{k}-{kind}', s, v[1], kind, sys.argv[2])
            for n, s in v[8].items(): build(f'{k}-cue-{n}', s, v[1], 'blow', sys.argv[2])
        json.dump(mix.used, open(os.path.join(sys.argv[2], 'grains.json'), 'w'), indent=0, ensure_ascii=False)
    else: table()

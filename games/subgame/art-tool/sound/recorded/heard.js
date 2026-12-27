// For a film taken frame by frame: writes down what the game itself plays, at the film's own time.
// In the page, before the first frame:   const heard = hears(play.ctx.audio)      (play = the running Play)
// before every step of the world:        heard.at(frame / 30)                     (frame = number of the picture in the film)
// at the end:                            JSON.stringify(heard.log)                 -> heard.json beside the pictures
globalThis.hears = (audio) => {
  const log = []; let t = 0; const play = audio.play.bind(audio), loop = audio.loop.bind(audio);
  audio.play = (n, o = {}) => { log.push({ t, n, v: o.volume ?? 1, r: o.rate ?? 1 }); return play(n, o); };
  const loops = []; audio.loop = (n, o = {}) => { const l = loop(n, o); loops.push({ n, l, was: '' }); return l; };
  return { log, at(now) { t = now; for (const q of loops) { const v = +(q.l.playing ? q.l.volume : 0).toFixed(3), r = +(q.l.rate ?? 1).toFixed(3); if (q.was !== v + '/' + r) { q.was = v + '/' + r; log.push({ t, loop: q.n, id: loops.indexOf(q), v, r }); } } } };
};

// Check game for the cards module. Not a real game: a deck, a hand, a table and a discard pile,
// with every change reported through platform events so a build can be tested by a script.
import { defineGame, type Ctx } from '../../engine/api/core';
import { cards, type Card } from '../../engine/api/cards';

interface Face { n: number }

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'play',
  scenes: {
    play: {
      controls: 'none',
      async enter(ctx: Ctx) {
        const state = () => ({
          deck: deck.at('deck').cards.map((c) => c.data.n), hand: deck.at('hand').cards.map((c) => c.data.n),
          table: deck.at('table').cards.map((c) => c.data.n), discard: deck.at('discard').cards.map((c) => c.data.n),
          handUp: deck.at('hand').cards.every((c) => c.faceUp), deckDown: deck.at('deck').cards.every((c) => !c.faceUp),
        });
        const deck = cards<Face>(ctx, {
          width: 90, height: 126,
          face: (d) => ({ color: '#f6f1e3', border: '#2b3050', text: String(d.n), corner: String(d.n), caption: d.n % 2 ? 'odd' : 'even' }),
          back: { color: '#3b4fd6', border: '#f6f1e3', text: '?', ink: '#f6f1e3' },
          onTap(card: Card<Face>) {
            if (card.pile === 'deck') { void deck.deal('deck', 'hand', 1); return; }
            if (card.pile === 'table') { void deck.move(card, 'discard'); return; }
            card.mark(true);
            ctx.platform.event('tap', { n: card.data.n, pile: card.pile });
          },
          canDrag: (card) => card.pile === 'hand',
          onDrop(card, over) {
            ctx.platform.event('drop', { n: card.data.n, over: over?.name ?? null });
            if (over?.name === 'table') void deck.move(card, 'table');
          },
        });
        deck.pile('deck', { x: -360, y: 60, layout: 'stack', faceUp: false });
        deck.pile('hand', { x: 0, y: -150, layout: 'fan', faceUp: true, maxWidth: 500, layer: 2 });
        deck.pile('table', { x: 0, y: 120, layout: 'row', faceUp: true });
        deck.pile('discard', { x: 360, y: 60, layout: 'stack', faceUp: true });
        deck.onMoved((card, from, to) => { ctx.platform.event('moved', { n: card.data.n, from, to, ...state() }); });

        deck.add('deck', Array.from({ length: 10 }, (_, i) => ({ n: i + 1 })));
        deck.shuffle('deck');
        const before = state().deck;
        const dealt = await deck.deal('deck', 'hand', 5);
        await deck.settled();
        ctx.platform.event('dealt', { before, dealt: dealt.map((c) => c.data.n), ...state() });
      },
    },
  },
});

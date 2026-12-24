// A large surface with cards and lines between them that can be moved around and zoomed: the workbench of a
// game is drawn on it. It knows nothing about games; it gets cards with a place and a size, the titles that
// stand above blocks of cards, and which cards are joined. The surface itself is React Flow.
// On a narrow screen the same cards are shown one under the other instead, because a canvas is no use on a phone.

import { Background, Controls, Handle, MarkerType, MiniMap, Position, ReactFlow, type Edge, type Node as FlowNode, type NodeChangeset, type NodeProps, type ReactFlowInstance } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { Wand2 } from 'lucide-react';
import { memo, useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { useT } from './i18n';
import { useBoards, type Place } from './store/board';
import { cx } from './ui';

export type Tone = 'wait' | 'now' | 'done' | 'bad';
/** `back` puts a card behind the others (a frame around a group of cards); `fixed` keeps it where the layout put it. */
export interface CanvasNode { id: string; x: number; y: number; w: number; h: number; content: ReactNode; tone?: Tone; back?: boolean; fixed?: boolean }
/** A line runs from the right side of a card to the left side of the next; with `down` from its bottom to the top of the next. Every line is a soft curve. */
export interface CanvasEdge { from: string; to: string; tone?: 'wait' | 'now' | 'done'; down?: boolean }
export interface CanvasTitle { id: string; x: number; y: number; text: string }

/** Put this class on the part of a card it can be dragged by; the rest of the card stays free for reading and pressing. */
export const GRIP = 'canvas-grip';
/** Put this class on a part of a card that scrolls by itself, so that the wheel does not zoom the canvas there. */
export const OWN_WHEEL = 'nowheel';

const BORDER: Record<Tone, string> = { wait: 'border-line', now: 'border-pri', done: 'border-ok/50', bad: 'border-err/60' };
const LINE = { wait: 'var(--line)', now: 'var(--pri)', done: 'var(--ok)' };
const MAP: Record<Tone, string> = { wait: 'var(--line)', now: 'var(--pri)', done: 'var(--ok)', bad: 'var(--err)' };
const NO_PLACES: Record<string, Place> = {};

function useNarrow(): boolean {
  const query = '(max-width: 639px)';
  const [narrow, set] = useState(() => typeof matchMedia !== 'undefined' && matchMedia(query).matches);
  useEffect(() => {
    const m = matchMedia(query);
    const on = () => set(m.matches);
    m.addEventListener('change', on);
    return () => m.removeEventListener('change', on);
  }, []);
  return narrow;
}

type CardData = { content: ReactNode; tone: Tone; w: number; h: number; back: boolean };
const end = '!h-px !w-px !min-h-0 !min-w-0 !border-0 !bg-transparent';
const Card = memo(function Card({ id, data }: NodeProps<FlowNode<CardData>>) {
  return (
    <div data-node={id} style={{ width: data.w, height: data.h }} className={cx('pointer-events-auto overflow-hidden rounded-xl border text-ink transition-colors duration-500', data.back ? 'border-dashed bg-card/40' : 'bg-card shadow-lg shadow-black/20', BORDER[data.tone])}>
      <Handle id="l" type="target" position={Position.Left} isConnectable={false} className={end} />
      <Handle id="t" type="target" position={Position.Top} isConnectable={false} className={end} />
      {data.content}
      <Handle id="r" type="source" position={Position.Right} isConnectable={false} className={end} />
      <Handle id="b" type="source" position={Position.Bottom} isConnectable={false} className={end} />
    </div>
  );
});
/** The name of a block of cards, standing above it. */
const Title = memo(function Title({ data }: NodeProps<FlowNode<{ text: string }>>) {
  return <div className="pointer-events-none whitespace-nowrap text-2xl font-semibold text-dim">{data.text}</div>;
});
const TYPES = { card: Card, title: Title };

/** `look`: the card to bring into the middle of the view; `n` changes with every request, so the same card can be asked for twice. */
export function Canvas({ id, nodes, edges, titles = [], className, look }: { id: string; nodes: CanvasNode[]; edges: CanvasEdge[]; titles?: CanvasTitle[]; className?: string; look?: { id: string; n: number } }) {
  const t = useT();
  const narrow = useNarrow();
  const saved = useBoards((s) => s.places[id]) ?? NO_PLACES;
  const put = useBoards((s) => s.put);
  const tidy = useBoards((s) => s.tidy);
  const flow = useRef<ReactFlowInstance<FlowNode, Edge> | null>(null);
  // While a card is being dragged its place lives here; it is written down for good when the drag ends.
  const [moving, setMoving] = useState<Record<string, Place>>({});
  // Once a card has a place of its own the block titles would stand over the wrong cards, so they belong to the automatic layout only.
  const free = Object.keys(saved).some((k) => nodes.some((n) => n.id === k)) || Object.keys(moving).length > 0;

  const flowNodes = useMemo((): FlowNode[] => [
    ...(free ? [] : titles.map((x): FlowNode => ({ id: 'title:' + x.id, type: 'title', position: { x: x.x, y: x.y }, data: { text: x.text }, draggable: false, selectable: false, connectable: false, width: 300, height: 36 }))),
    ...nodes.map((n): FlowNode => ({
      id: n.id, type: 'card', position: moving[n.id] ?? saved[n.id] ?? { x: n.x, y: n.y }, width: n.w, height: n.h, measured: { width: n.w, height: n.h }, draggable: !n.fixed, dragHandle: '.' + GRIP, connectable: false, zIndex: n.back ? 0 : 1,
      data: { content: n.content, tone: n.tone ?? 'wait', w: n.w, h: n.h, back: !!n.back } satisfies CardData,
      // Size and line ends are given, not measured, so the canvas can draw at once and a card can be dragged at once.
      handles: [
        { id: 'l', type: 'target', position: Position.Left, x: 0, y: n.h / 2, width: 1, height: 1 },
        { id: 'r', type: 'source', position: Position.Right, x: n.w, y: n.h / 2, width: 1, height: 1 },
        { id: 't', type: 'target', position: Position.Top, x: n.w / 2, y: 0, width: 1, height: 1 },
        { id: 'b', type: 'source', position: Position.Bottom, x: n.w / 2, y: n.h, width: 1, height: 1 },
      ],
    })),
  ], [nodes, titles, saved, moving, free]);

  const flowEdges = useMemo((): Edge[] => edges.map((e) => ({
    id: e.from + '>' + e.to, source: e.from, target: e.to, sourceHandle: e.down ? 'b' : 'r', targetHandle: e.down ? 't' : 'l', type: 'default', animated: e.tone === 'now', focusable: false, selectable: false,
    // The arrow head says which way the work goes.
    markerEnd: { type: MarkerType.ArrowClosed, color: LINE[e.tone ?? 'wait'], width: 18, height: 18 },
    style: { stroke: LINE[e.tone ?? 'wait'], strokeWidth: 1.5, opacity: e.tone === 'done' ? 0.55 : 1, strokeDasharray: e.tone === 'wait' || !e.tone ? '4 6' : undefined },
  })), [edges]);

  // The canvas reports a drag as a set of changes; applying it to the cards as they are now gives the new places.
  const shown = useRef(flowNodes);
  shown.current = flowNodes;
  const onNodesChange = useCallback((changes: NodeChangeset<FlowNode>) => {
    const before = new Map(shown.current.map((n) => [n.id, n.position]));
    const next = changes.applyTo(shown.current).filter((n) => { const p = before.get(n.id); return n.type === 'card' && p && (p.x !== n.position.x || p.y !== n.position.y); });
    if (next.length) setMoving((m) => ({ ...m, ...Object.fromEntries(next.map((n) => [n.id, n.position])) }));
  }, []);
  const keep = useCallback((_: unknown, node: FlowNode) => {
    if (node.type !== 'card') return;
    put(id, { [node.id]: { x: Math.round(node.position.x), y: Math.round(node.position.y) } });
    setMoving({});
  }, [id, put]);
  const whole = useCallback(() => { void flow.current?.fitView({ padding: 0.08, maxZoom: 1, duration: 500 }); }, []);
  useEffect(() => {
    const n = look && shown.current.find((x) => x.id === look.id);
    if (!n || !flow.current) return;
    void flow.current.setCenter(n.position.x + (n.width ?? 0) / 2, n.position.y + (n.height ?? 0) / 2, { zoom: Math.max(flow.current.getZoom(), 0.6), duration: 500 });
  }, [look]);
  const neat = useCallback(() => { setMoving({}); tidy(id); setTimeout(whole, 50); }, [id, tidy, whole]);
  // A new row of cards (a change was asked for) is brought into view.
  const count = nodes.length;
  const last = useRef(count);
  useEffect(() => { if (count > last.current && last.current > 0) setTimeout(whole, 50); last.current = count; }, [count, whole]);

  if (narrow) {
    return <div className={cx('space-y-3', className)} data-canvas="list">{nodes.filter((n) => !n.back).map((n) => <div key={n.id} data-node={n.id} className={cx('overflow-hidden rounded-xl border bg-card', BORDER[n.tone ?? 'wait'])}>{n.content}</div>)}</div>;
  }
  return (
    <div data-canvas="free" className={cx('overflow-hidden rounded-2xl border border-line', className)}>
      <ReactFlow nodes={flowNodes} edges={flowEdges} nodeTypes={TYPES} onNodesChange={onNodesChange} onNodeDragStop={keep} onInit={(f) => { flow.current = f; }}
        forceColorMode="dark" fitView fitViewOptions={{ padding: 0.08, maxZoom: 1 }} minZoom={0.08} maxZoom={2}
        nodesConnectable={false} elementsSelectable={false} deleteKeyCode={null} proOptions={{ hideAttribution: true }} style={{ background: 'var(--panel)' }}>
        <Background color="var(--line)" gap={24} size={1.3} />
        <Controls showInteractive={false} position="bottom-left">
          <button type="button" className="react-flow__controls-button" data-action="tidy" onClick={neat} title={t('board.tidy')} aria-label={t('board.tidy')}><Wand2 size={14} /></button>
        </Controls>
        <MiniMap pannable zoomable position="bottom-right" style={{ background: 'var(--card)' }} maskColor="rgba(0,0,0,0.5)"
          nodeColor={(n) => (n.type === 'card' ? MAP[(n.data as CardData).tone] : 'transparent')} nodeStrokeWidth={0} />
      </ReactFlow>
    </div>
  );
}

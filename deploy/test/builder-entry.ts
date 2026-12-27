// Test only: the generation service with stand-in models, plus a way to wake it and to look into its stores over HTTP.
import service, { Builder as Real, ContainerProxy, Wake, type Env } from '../builder/src/index';
export { ContainerProxy, Wake };

export class Builder extends Real {
  constructor(ctx: DurableObjectState<{}>, env: Env) {
    super(ctx, env);
    this.envVars = { ...this.envVars, GEN_MODELS: 'fake', GEN_IDLE_SECONDS: '5' };
  }
}
Builder.outboundByHost = Real.outboundByHost!;

export default {
  async fetch(req: Request, env: Env, ctx: ExecutionContext) {
    const url = new URL(req.url), path = url.pathname.slice(1);
    if (path === 'wake') { await service.scheduled({} as ScheduledController, env); return new Response('woken'); }
    if (path === 'state') return Response.json(await env.BUILDER.get(env.BUILDER.idFromName('gen')).getState());
    if (path === 'sql') return Response.json((await env.DB.prepare(await req.text()).all()).results);
    if (path === 'projects' || path === 'builds') {
      const { objects } = await env[path === 'builds' ? 'BUILDS' : 'PROJECTS'].list({ prefix: url.searchParams.get('prefix') ?? '', include: ['httpMetadata'] });
      return Response.json(objects.map((o) => ({ key: o.key, size: o.size, type: o.httpMetadata?.contentType, encoding: o.httpMetadata?.contentEncoding })));
    }
    if (path === 'build') {
      const o = await env.BUILDS.get(url.searchParams.get('key') ?? '');
      return new Response(o && (o.httpMetadata?.contentEncoding === 'gzip' ? o.body.pipeThrough(new DecompressionStream('gzip')) : o.body), { status: o ? 200 : 404 });
    }
    if (path === 'current') return new Response(await env.BUILDS.get(`${url.searchParams.get('game')}/current`).then((o) => o?.text()));
    return new Response('ready');
  },
};

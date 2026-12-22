// Test only: the build service plus a way to put a job in the queue over HTTP.
import service, { Builder, type Job } from '../builder/src/index';
export { Builder };

export default {
  queue: service.queue,
  async fetch(req: Request, env: { JOBS: Queue<Job>; PROJECTS: R2Bucket; BUILDS: R2Bucket }) {
    const url = new URL(req.url);
    if (req.method === 'POST') { await env.JOBS.send(await req.json<Job>()); return new Response('queued'); }
    if (req.method === 'PUT') { await env.PROJECTS.put(url.pathname.slice(1), await req.arrayBuffer()); return new Response('stored'); }
    if (url.searchParams.has('list')) return Response.json((await env.BUILDS.list({ prefix: url.pathname.slice(1), include: ['httpMetadata'] })).objects.map((o) => [o.key, o.size, o.httpMetadata?.contentType]));
    const object = await env.PROJECTS.get(url.pathname.slice(1));
    return object ? new Response(object.body) : new Response('none', { status: 404 });
  },
};

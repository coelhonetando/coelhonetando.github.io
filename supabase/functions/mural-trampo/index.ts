const trustedOrigin = 'https://coelhonetando.com.br';
const serverUrl = Deno.env.get('SUPABASE_URL');
const serverKey = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY');
const validInstagram = (s: unknown): s is string =>
  typeof s === 'string' && /^[a-z0-9_](?:[a-z0-9_.]{0,28}[a-z0-9_])?$/.test(s) && !s.includes('..');
const validRole = (s: unknown): s is string =>
  typeof s === 'string' && s.length >= 3 && s.length <= 100 && /[\p{L}]/u.test(s) &&
  !/@|https?:|www\.|[\d\s.+()-]{7,}\d|[\u0000-\u001f\u007f]/i.test(s);
async function readSmallJson(request: Request) {
  const reader = request.body?.getReader();
  if (!reader) throw Error();
  const decoder = new TextDecoder('utf-8', {fatal:true});
  let bytes = 0;
  let text = '';
  try {
    while (true) {
      const {done, value} = await reader.read();
      if (done) break;
      bytes += value.length;
      if (bytes > 1500) throw Error();
      text += decoder.decode(value, {stream:true});
    }
    return JSON.parse(text + decoder.decode());
  } finally { await reader.cancel().catch(() => {}); }
}
Deno.serve(async (request: Request) => {
  const origin = request.headers.get('origin');
  const headers = {
    'Access-Control-Allow-Origin': trustedOrigin,
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
    'Vary': 'Origin',
  };
  const reply = (status: number, body: unknown) => new Response(JSON.stringify(body), {status,headers});
  if (origin && origin !== trustedOrigin) return reply(403,{ok:false});
  if (request.method === 'OPTIONS') return new Response(null,{status:204,headers});
  if (!serverUrl || !serverKey) return reply(503,{ok:false});
  const api = new URL('/rest/v1/trampo_anuncios', serverUrl);
  const auth = {'apikey':serverKey, 'Authorization':'Bearer '+serverKey};
  try {
    if (request.method === 'GET') {
      api.search = new URLSearchParams({
        select:'role,instagram',status:'eq.approved',expires_at:'gt.'+new Date().toISOString(),
        order:'submitted_at.desc',limit:'250',
      }).toString();
      const result = await fetch(api,{headers:auth,signal:AbortSignal.timeout(5000)});
      if (!result.ok) return reply(503,{ok:false});
      return reply(200,{announcements:await result.json()});
    }
    if (request.method !== 'POST') return reply(405,{ok:false});
    if (origin !== trustedOrigin) return reply(403,{ok:false});
    if (request.headers.get('content-type')?.split(';')[0]?.trim() !== 'application/json') return reply(415,{ok:false});
    let data;
    try { data = await readSmallJson(request); } catch { return reply(400,{ok:false}); }
    if (!data || typeof data !== 'object' || Object.keys(data).sort().join(',') !== 'instagram,notice,role')
      return reply(400,{ok:false});
    const role = typeof data.role === 'string' ? data.role.trim() : null;
    if (!validRole(role) || !validInstagram(data.instagram) || data.notice !== 'mural-v1') return reply(400,{ok:false});
    const rpc = new URL('/rest/v1/rpc/trampo_enviar',serverUrl);
    const result = await fetch(rpc,{
      method:'POST',headers:{...auth,'Content-Type':'application/json'},
      body:JSON.stringify({p_role:role,p_instagram:data.instagram,p_notice:'mural-v1'}),
      signal:AbortSignal.timeout(5000),
    });
    if (!result.ok) return reply(503,{ok:false});
    const status = await result.json();
    return [201,409,429].includes(status) ? reply(status,{ok:status===201}) : reply(503,{ok:false});
  } catch { return reply(503,{ok:false}); }
});

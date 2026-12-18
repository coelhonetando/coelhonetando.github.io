export function plain(s) { return String(s ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase(); }
export function validPoint(p) {
  return Number.isFinite(p?.latitude) && Math.abs(p.latitude) <= 90 &&
    Number.isFinite(p?.longitude) && Math.abs(p.longitude) <= 180;
}
export function distance(a,b) {
  const r=Math.PI/180, x=(b.latitude-a.latitude)*r, y=(b.longitude-a.longitude)*r;
  const n=Math.sin(x/2)**2+Math.cos(a.latitude*r)*Math.cos(b.latitude*r)*Math.sin(y/2)**2;
  return 12742000*Math.asin(Math.sqrt(Math.min(1,n)));
}
export function nearby(pos, list, accuracy) {
  if (!validPoint(pos) || !Number.isFinite(accuracy) || accuracy<0 || accuracy>100) return {kind:'imprecise', picks:[]};
  const picks=list.filter(validPoint).map(p=>({p, d:distance(pos,p)})).sort((a,b)=>a.d-b.d);
  if (!picks.length || picks[0].d>150) return {kind:'none',picks:[]};
  const close=picks.filter(x=>x.d<=150 && x.d-picks[0].d<=Math.max(18,accuracy*2));
  return {kind:close.length>1?'multiple':'nearest', picks:close};
}
export function safeLink(raw, allowed) {
  try { const u=new URL(raw);return u.protocol==='https:' && !u.username && !u.password &&
    !u.port && allowed.includes(u.hostname) ? u : null; } catch { return null; }
}

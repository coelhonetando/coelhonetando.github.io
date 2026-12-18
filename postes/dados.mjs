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

export const city = 'Coelho Neto, Maranhão, Brasil';
export function streetKey(p) { return plain([p.rua,p.bairro].join('|').trim()); }
export function streetQuery(p) { return [p.rua, p.bairro, city].filter(Boolean).join(', '); }
export function queryFor(p) { return validPoint(p) ? p.latitude+','+p.longitude : streetQuery(p); }
export function googleLink(q) {
  const u=new URL('https://www.google.com/maps/search/'); u.searchParams.set('api','1');u.searchParams.set('query',q);return u;
}
export function googleEmbed(q,zoom) {
  const u=new URL('https://www.google.com/maps');
  for(const [key,value] of Object.entries({q,z:zoom,output:'embed',hl:'pt-BR'}))u.searchParams.set(key,value);
  return u;
}
export function streetsFrom(list, verified=[]) {
  const streets=new Map(verified.filter(p=>p.rua).map(p=>[streetKey(p),{...p,postes:[]}]));
  for(const p of list){
    const key=streetKey(p);
    if(!streets.has(key))streets.set(key,{rua:p.rua,bairro:p.bairro,postes:[]});
    streets.get(key).postes.push(p);
  }
  return [...streets.values()].sort((a,b)=>a.rua.localeCompare(b.rua,'pt-BR'));
}
const xml=s=>String(s??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'})[x]);
const marker=(p,name,text,style)=>'<Placemark><name>'+xml(name)+'</name><description>'+xml(text)+'</description><styleUrl>#'+style+'</styleUrl><Point><coordinates>'+p.longitude+','+p.latitude+',0</coordinates></Point></Placemark>';
export function coordsKml(streets,poles){
  return '<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>Ruas e postes de Coelho Neto</name>'+
  '<Style id="rua"><IconStyle><color>ffff7632</color></IconStyle></Style><Style id="poste"><IconStyle><color>ff00ccff</color></IconStyle></Style>'+
  '<Folder><name>Ruas: ponto de referência</name>'+streets.filter(validPoint).map(s=>marker(s,s.rua,streetQuery(s),'rua')).join('')+'</Folder>'+
  '<Folder><name>Postes: localização confirmada</name>'+poles.filter(validPoint).map(p=>marker(p,'Poste '+p.numero+' · '+p.codigo,streetQuery(p)+'\n'+(safeLink(p.ficha,['drive.google.com'])?.href??''),'poste')).join('')+'</Folder>'+
  '</Document></kml>';
}
const csv=s=>'"'+String(s??'').replace(/^[\s\uFEFF]*[=+@-]/m,x=>"'"+x).replace(/"/g,'""')+'"';
export function catalogCsv(streets,poles){
  const row=(p,type)=>[type,p.rua,p.bairro,city,p.numero,p.codigo,validPoint(p)?p.latitude:null,validPoint(p)?p.longitude:null,validPoint(p)?'Confirmada':'Não confirmada',safeLink(p.ficha,['drive.google.com'])?.href??''];
  return '\uFEFF'+[['Tipo','Via','Bairro','Município, estado e país','Número do poste','Código','Latitude','Longitude','Posição','Ficha'],...streets.map(s=>row(s,'Rua')), ...poles.map(p=>row(p,'Poste'))].map(row=>row.map(v=>typeof v==='number'?String(v):csv(v)).join(',')).join('\r\n');
}

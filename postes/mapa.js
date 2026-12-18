import {plain,validPoint,nearby,safeLink} from './dados.mjs';
const by=id=>document.getElementById(id);
const list=by('lista'),status=by('status'),finder=by('busca'),locate=by('localizar');
const makers=new Map();
let all=[], map=null, position=null, nearbyIds=[], active=null;
const trusted={pdf:['drive.google.com'],gm:['www.google.com','maps.google.com','maps.app.goo.gl'],wa:['wa.me','api.whatsapp.com']};
function el(tag,t,cls){const n=document.createElement(tag);if(t)n.textContent=t;if(cls)n.className=cls;return n;}
function link(label,u,cl='secondary') {
  const a=el('a',label,cl); a.href=u.href; a.target='_blank';a.rel='noopener noreferrer';return a;
}
function pdf(p){return safeLink(p.ficha, trusted.pdf);}
function details(p,mini=false){
  const box=el('div');box.append(el(mini?'strong':'h3','Poste '+p.numero+' · '+p.codigo));
  box.append(el('p',[p.rua,p.bairro,p.cep&&'CEP '+p.cep].filter(Boolean).join(' · '),'place'));
  if(Number.isInteger(p.lampadas)) box.append(el('p',p.lampadas+' '+(p.lampadas===1?'lâmpada':'lâmpadas'),'place'));
  const controls=el('div',null,'actions'); const f=pdf(p);
  if(f) controls.append(link('Abrir ficha',f));
  const g=safeLink(p.mapa,trusted.gm);
  if(g) controls.append(link('Abrir no Maps',g));
  const w=safeLink(p.whatsapp,trusted.wa);
  if(w) controls.append(link('Avisar no WhatsApp',w,'action'));
  if(!mini && map && validPoint(p)){
    const b=el('button','Ver no mapa','secondary');b.type='button';b.onclick=()=>select(p,true);controls.append(b);
  }
  for(const qr of p.qrs||[]){
    const l=safeLink(qr.url,trusted.pdf);
    if(l&&l.href!==f?.href) controls.append(link('Ficha: '+qr.lado,l));
  }
  if(controls.children.length)box.append(controls);
  return box;
}
function select(p, jump=false) {
  active=p.codigo;
  for(const item of list.children)item.classList.toggle('is-selected',item.dataset.code===active);
  if(jump && map && validPoint(p)){
    map.setView([p.latitude,p.longitude],18);
    makers.get(p.codigo)?.openPopup();
    by('mapa').scrollIntoView({block:'nearest'});
  }
}
function render(){
  const q=plain(finder.value.trim()); const visible=all.filter(p=>plain([p.codigo,p.numero,p.rua,p.bairro,p.cep].join(' ')).includes(q));
  const sorted=[...visible].sort((a,b)=>(nearbyIds.includes(b.codigo)?1:0)-(nearbyIds.includes(a.codigo)?1:0));
  list.replaceChildren();
  for(const m of makers.values())m.remove();
  for(const p of sorted){
    const li=el('li',null,'pole');li.dataset.code=p.codigo;if(active===p.codigo)li.classList.add('is-selected');
    li.append(details(p));
    if(nearbyIds.includes(p.codigo))li.append(el('span','Perto de você','tag'));
    if(!validPoint(p))li.append(el('p','Posição exata ainda não confirmada.','place'));
    list.append(li);
    if(map && validPoint(p)){
      if(!makers.has(p.codigo)){
        const icon=L.divIcon({className:'map-pin',html:p.numero,iconSize:[34,34],iconAnchor:[17,17]});
        makers.set(p.codigo,L.marker([p.latitude,p.longitude],{icon,title:'Poste '+p.codigo,alt:'Poste '+p.codigo}).bindPopup(details(p,true)).on('click',()=>select(p)));
      }
      makers.get(p.codigo).addTo(map);
    }
  }
  if(!sorted.length)list.append(el('li',q?'Nenhum poste encontrado.':'Ainda não há fichas disponíveis.'));
  if(q) status.textContent=visible.length+' '+(visible.length===1?'resultado':'resultados')+'.';
}
function mapUnavailable(){
  if(!map)by('mapa').hidden=true;
  by('erro-mapa').hidden=false;
}
function bootMap(){
  if(!window.L){mapUnavailable();return;}
  try{
    map=L.map('mapa',{scrollWheelZoom:false}).setView([-4.253,-43.012],13);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{
      maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).on('tileerror',()=>{by('erro-mapa').hidden=false;}).addTo(map);
    const points=all.filter(validPoint);
    if(points.length===1)map.setView([points[0].latitude,points[0].longitude],17);
    if(points.length>1)map.fitBounds(points.map(p=>[p.latitude,p.longitude]),{padding:[26,26],maxZoom:17});
  }catch{map=null;mapUnavailable();}
}
finder.addEventListener('input',render);
locate.addEventListener('click',()=>{
  if(!navigator.geolocation){status.textContent='O navegador não disponibilizou a localização. Busque por rua ou código.';return;}
  if(!all.some(validPoint)){status.textContent='Ainda não há postes com coordenadas confirmadas para comparar com sua localização.';return;}
  locate.disabled=true;status.textContent='Buscando sua localização…';
  navigator.geolocation.getCurrentPosition(({coords})=>{
    locate.disabled=false; finder.value='';
    const r=nearby(coords,all,coords.accuracy);
    nearbyIds=r.picks.map(({p})=>p.codigo); active=r.picks[0]?.p.codigo??null;
    render();
    if(r.kind==='imprecise') {status.textContent='O GPS está impreciso. Tente em local aberto ou busque por rua ou código.';return;}
    if(r.kind==='none'){status.textContent='Nenhum poste cadastrado foi encontrado a até 150 m de você.';return;}
    if(r.kind==='multiple') status.textContent='Há mais de um poste perto de você. Compare a numeração com a placa.';
    if(r.kind==='nearest'){
      const {p,d}=r.picks[0];
      status.textContent='Mais próximo no cadastro: poste '+p.numero+' ('+p.codigo+'), a cerca de '+Math.round(d)+' m. Confira a placa.';
      if(map){position?.remove();position=L.circleMarker([coords.latitude,coords.longitude],{radius:7,color:'#1c5dbb',fillOpacity:.65}).bindTooltip('Sua posição aproximada').addTo(map);map.fitBounds([[coords.latitude,coords.longitude],[p.latitude,p.longitude]],{padding:[45,45],maxZoom:18});}
    }
  },err=>{locate.disabled=false;status.textContent=err.code===1?'Acesso à localização não autorizado. Você ainda pode buscar por rua ou código.':'Não consegui obter a localização. Confira o GPS ou busque por rua ou código.';},{enableHighAccuracy:true,timeout:12000,maximumAge:0});
});
try{
  const r=await fetch('./postes.json');
  if(!r.ok)throw Error('cadastro indisponível');
  const data=await r.json();
  all=[...new Map(data.filter(p=>typeof p.codigo==='string'&&/^[A-Z0-9-]{1,32}$/.test(p.codigo)&&typeof p.numero==='string'&&/^\d{1,8}$/.test(p.numero)).map(p=>[p.codigo,p])).values()];
  bootMap();render();
  const n=all.filter(validPoint).length;
  by('sem-pinos').hidden=n>0;
  status.textContent=n+' '+(n===1?'poste no mapa':'postes no mapa')+' · '+all.length+' '+(all.length===1?'ficha disponível':'fichas disponíveis')+'.';
}catch{status.textContent='Não consegui carregar o cadastro. Tente atualizar a página.';mapUnavailable();}

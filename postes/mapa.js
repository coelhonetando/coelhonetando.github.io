import {plain,validPoint,nearby,safeLink,queryFor,googleLink,googleEmbed,streetsFrom,coordsKml,catalogCsv} from './dados.mjs?v=2';
const by=id=>document.getElementById(id);
const list=by('lista'),status=by('status'),finder=by('busca'),locate=by('localizar'),map=by('mapa');
let all=[], streets=[], nearbyIds=[], active=null, summary='';
const demoMode=new URLSearchParams(window.location.search).get('teste')==='1';
const demoPin='-4.2576151,-43.0248395';
function demoStreet(s){return demoMode && plain(s.rua).trim()==='avenida dos apostolos' && !validPoint(s);}
const trusted={pdf:['drive.google.com'],wa:['wa.me','api.whatsapp.com']};
function el(tag,t,cls){const n=document.createElement(tag);if(t)n.textContent=t;if(cls)n.className=cls;return n;}
function link(label,u,cl='secondary') {
  const a=el('a',label,cl); a.href=u.href; a.target='_blank';a.rel='noopener noreferrer';return a;
}
function button(label,click) {
  const b=el('button',label,'secondary');b.type='button'; b.addEventListener('click',click);return b;
}
function show(q,title,note,zoom,linkLabel='Abrir no Google Maps'){
  const src=googleEmbed(q,zoom).href;
  by('map-title').textContent=title;
  by('map-detail').textContent=note;
  by('abrir-google').href=googleLink(q).href;
  by('abrir-google').textContent=linkLabel;
  map.title=title;
  if(map.getAttribute('src')!==src)map.src=src;
  map.scrollIntoView({block:'nearest'});
}
function showStreet(s){
  show(queryFor(s),'Google Maps · '+s.rua,validPoint(s)?'Ponto de referência da rua, não de um poste.':'Busca por nome. O Google pode aproximar o endereço; não é um pino confirmado.',17);
}
function showDemo(){
  show(demoPin,'Google Maps · Pino de teste','Demonstração em Coelho Neto. Este ponto não indica a posição da Avenida dos Apóstolos nem do poste 03.',17,'Abrir pino de teste no Google Maps');
}
function showPole(p){
  active=p.codigo;render(false);
  show(queryFor(p),'Google Maps · Poste '+p.numero+' ('+p.codigo+')','Pino do poste com localização confirmada.',19);
}
function details(p){
  const li=el('li',null,'pole');
  if(active===p.codigo)li.classList.add('is-selected');
  li.append(el('h4','Poste '+p.numero+' · '+p.codigo));
  if(nearbyIds.includes(p.codigo))li.append(el('span','Perto de você','tag'));
  if(!validPoint(p))li.append(el('p','Posição exata ainda não confirmada.','place'));
  if(Number.isInteger(p.lampadas))li.append(el('p',p.lampadas+' '+(p.lampadas===1?'lâmpada':'lâmpadas'),'place'));
  const controls=el('div',null,'actions');const f=safeLink(p.ficha,trusted.pdf);
  if(f)controls.append(link('Abrir ficha',f));
  if(validPoint(p)){
    controls.append(button('📍 Ver pino do poste',()=>showPole(p)));
    controls.append(link('Abrir poste no Google Maps',googleLink(queryFor(p))));
  }
  const w=safeLink(p.whatsapp,trusted.wa);
  if(w)controls.append(link('Avisar no WhatsApp',w,'action'));
  for(const qr of p.qrs||[]){
    const href=safeLink(qr.url,trusted.pdf);
    if(href&&href.href!==f?.href)controls.append(link('Ficha: '+qr.lado,href));
  }
  li.append(controls);return li;
}
function render(updateStatus=true){
  const q=plain(finder.value.trim());
  list.replaceChildren();let count=0;
  for(const s of streets){
    const streetMatch=plain([s.rua,s.bairro].join(' ')).includes(q);
    const poles=s.postes.filter(p=>streetMatch||plain([p.codigo,p.numero,p.cep].join(' ')).includes(q));
    if(!streetMatch&&!poles.length)continue;
    count++;
    const li=el('li',null,'street');li.append(el('h3',s.rua));
    li.append(el('p',s.bairro,'place'));
    const controls=el('div',null,'actions');
    controls.append(button(validPoint(s)?'📍 Ver referência da rua':'Buscar rua no mapa',()=>showStreet(s)));
    controls.append(link(validPoint(s)?'Abrir rua no Google Maps':'Buscar no Google Maps',googleLink(queryFor(s))));
    if(demoStreet(s))controls.append(button('📍 Ver pino de teste',showDemo));
    li.append(controls);
    if(poles.length){
      const items=el('ul',null,'poles');
      [...poles].sort((a,b)=>Number(nearbyIds.includes(b.codigo))-Number(nearbyIds.includes(a.codigo))).forEach(p=>items.append(details(p)));
      li.append(items);
    }
    list.append(li);
  }
  if(!count)list.append(el('li',q?'Nenhuma rua ou poste encontrado.':'Ainda não há fichas disponíveis.'));
  if(updateStatus)status.textContent=q?count+' '+(count===1?'rua encontrada.':'ruas encontradas.'):summary;
}
function download(contents,mime,filename){
  const url=URL.createObjectURL(new Blob([contents],{type:mime}));const a=el('a');a.href=url;a.download=filename;
  document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
}
finder.addEventListener('input',()=>render());
by('exportar-csv').addEventListener('click',()=>download(catalogCsv(streets,all),'text/csv;charset=utf-8','cadastro-ruas-postes-coelho-neto.csv'));
by('exportar-kml').addEventListener('click',()=>download(coordsKml(streets,all),'application/vnd.google-earth.kml+xml','pinos-coelho-neto.kml'));
locate.addEventListener('click',()=>{
  if(!navigator.geolocation){status.textContent='O navegador não disponibilizou a localização. Busque por rua ou código.';return;}
  if(!all.some(validPoint)){status.textContent='Ainda não há postes com coordenadas confirmadas para comparar com sua localização.';return;}
  locate.disabled=true;status.textContent='Buscando sua localização…';
  navigator.geolocation.getCurrentPosition(({coords})=>{
    locate.disabled=false;finder.value='';
    const r=nearby(coords,all,coords.accuracy);
    nearbyIds=r.picks.map(({p})=>p.codigo);active=r.picks[0]?.p.codigo??null;
    render(false);
    if(r.kind==='imprecise'){status.textContent='O GPS está impreciso. Tente em local aberto ou busque por rua ou código.';return;}
    if(r.kind==='none'){status.textContent='Nenhum poste cadastrado foi encontrado a até 150 m de você.';return;}
    if(r.kind==='multiple'){status.textContent='Há mais de um poste perto de você. Compare a numeração com a placa.';return;}
    const {p,d}=r.picks[0];showPole(p);
    status.textContent='Mais próximo no cadastro: poste '+p.numero+' ('+p.codigo+'), a cerca de '+Math.round(d)+' m. Confira a placa.';
  },err=>{locate.disabled=false;status.textContent=err.code===1?'Acesso à localização não autorizado. Você ainda pode buscar por rua ou código.':'Não consegui obter a localização. Confira o GPS ou busque por rua ou código.';},{enableHighAccuracy:true,timeout:12000,maximumAge:0});
});
try{
  const get=async path=>{const r=await fetch(path,{cache:'no-cache'});if(!r.ok)throw Error('cadastro indisponível');return r.json();};
  const [poles,roads]=await Promise.all([get('./postes.json'),get('./ruas.json').catch(()=>[])]);
  all=[...new Map(poles.filter(p=>typeof p.rua==='string'&&typeof p.codigo==='string'&&/^[A-Z0-9-]{1,32}$/.test(p.codigo)&&typeof p.numero==='string'&&/^\d{1,8}$/.test(p.numero)).map(p=>[p.codigo,p])).values()];
  streets=streetsFrom(all,roads);
  const n=all.filter(validPoint).length+streets.filter(validPoint).length;
  by('sem-pinos').hidden=n>0;
  by('exportar-csv').disabled=!streets.length;
  by('exportar-kml').disabled=!n;
  if(!n)by('export-info').prepend('O KML fica disponível quando houver um pino confirmado. ');
  summary=streets.length+' '+(streets.length===1?'rua cadastrada':'ruas cadastradas')+' · '+all.length+' '+(all.length===1?'ficha de poste':'fichas de postes')+' · '+n+' '+(n===1?'pino confirmado':'pinos confirmados')+'.';
  render();
  if(streets.some(demoStreet))showDemo();
}catch{status.textContent='Não consegui carregar o cadastro. Tente atualizar a página.';}

import { endpoint } from './config.js';
const $ = s => document.querySelector(s);
const clean = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
const validHandle = s => /^[a-z0-9_](?:[a-z0-9_.]{0,28}[a-z0-9_])?$/i.test(s) && !s.includes('..');
const validRole = s => typeof s === 'string' && s.length >= 3 && s.length <= 100 && /[\p{L}]/u.test(s) && !/@|https?:|www\.|[\d\s.+()-]{7,}\d|[\u0000-\u001f\u007f]/i.test(s);
const regionalEndpoint = endpoint ? endpoint + '?forceFunctionRegion=sa-east-1' : '';
let ads = [], draft, ready = false;
function render() {
 const term = clean($('#q').value);
 const visible = ads.filter(ad => clean(ad.role).includes(term));
 $('#cards').replaceChildren(...visible.map(ad => {
  const card = document.createElement('article'); card.className = 'card';
  const group = document.createElement('div'), role = document.createElement('strong'), handle = document.createElement('span'), link = document.createElement('a');
  role.textContent = ad.role; handle.textContent = '@' + ad.instagram;
  link.href = 'https://www.instagram.com/' + encodeURIComponent(ad.instagram) + '/';
  link.textContent = 'Chamar no Instagram ↗'; link.target = '_blank'; link.rel = 'noopener noreferrer';
  group.append(role,handle); card.append(group,link); return card;
 }));
 $('#feedState').textContent = visible.length ? '' : (term ? 'Nenhum anúncio encontrado.' : 'Ainda não há anúncios aprovados.');
}
$('#q').addEventListener('input', () => {if (ready) render();});
$('#open').onclick = () => {$('#draft').reset();$('#ig').setCustomValidity('');$('#role').setCustomValidity('');$('#draft').hidden = false;$('#review').hidden = true;$('#form').showModal();};
for (const field of [$('#ig'),$('#role')]) field.oninput = () => field.setCustomValidity('');
$('#draft').onsubmit = e => {
 e.preventDefault();
 const role = $('#role').value.trim(), instagram = $('#ig').value.trim().replace(/^@/,'').toLowerCase();
 if (!validHandle(instagram)) {$('#ig').setCustomValidity('Informe um @ válido do Instagram.');$('#ig').reportValidity();return;}
 if (!validRole(role)) {$('#role').setCustomValidity('Informe somente a função, sem telefone, link ou documento.');$('#role').reportValidity();return;}
 draft = {role,instagram,notice:'mural-v1'}; $('#prole').textContent = role; $('#pig').textContent = '@'+instagram;
 $('#formState').textContent = '';$('#send').hidden = false;$('#back').hidden = false;
 $('#draft').hidden = true;$('#review').hidden = false;$('#send').focus();
};
$('#back').onclick = () => {$('#draft').hidden=false;$('#review').hidden=true;$('#role').focus();};
document.querySelectorAll('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close());
$('#send').onclick = async () => {
 const b = $('#send'); b.disabled = true;$('#formState').textContent = 'Enviando…';
 try {
  const r = await fetch(regionalEndpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(draft),signal:AbortSignal.timeout(10000)});
  if (r.status === 409) {$('#formState').textContent = 'Já há um anúncio ativo ou em análise para esse perfil.';return;}
  if (r.status === 429) {$('#formState').textContent = 'O mural recebeu muitos envios. Tente novamente mais tarde.';return;}
  if (!r.ok) throw Error();
  $('#formState').textContent = 'Recebido. Seu anúncio está em análise e ainda não está público.'; b.hidden=true;$('#back').hidden=true;draft=null;$('#draft').reset();
 } catch {$('#formState').textContent = 'Não foi possível confirmar o envio. Você pode tentar novamente.';} finally {b.disabled=false;}
};
if (/^https:\/\/[a-z0-9]+\.supabase\.co\/functions\/v1\/mural-trampo$/.test(endpoint)) {
 $('#feedState').textContent = 'Buscando anúncios…';
 try {
  const res = await fetch(regionalEndpoint,{cache:'no-store',signal:AbortSignal.timeout(10000)});
  if (!res.ok) throw Error();
  const data = await res.json();
  if (!Array.isArray(data.announcements)) throw Error();
  ads = data.announcements.filter(a => a && validRole(a.role) && typeof a.instagram==='string' && validHandle(a.instagram));
  ready = true; $('#open').disabled = false; render();
 } catch {$('#feedState').textContent = 'Mural indisponível no momento. Tente novamente mais tarde.';}
}

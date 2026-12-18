(() => {
  "use strict";
  if (document.querySelector('header[data-cn-menu="3"]')) return;
  const old = document.querySelector('body > header');
  if (!old || !old.querySelector('nav')) return;
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = '/assets/navegacao.css?v=4';
  document.head.append(css);
  const template = document.createElement('template');
  template.innerHTML = "<header class=\"cn-site-header\" data-cn-menu=\"3\"><div class=\"cn-site-inner\"><a class=\"cn-site-home\" href=\"/\" aria-label=\"Coelhonetando, página inicial\"><span class=\"cn-site-logo\" aria-hidden=\"true\">CN</span><span>Coelhonetando</span></a><nav class=\"cn-site-nav cn-nav-desktop\" aria-label=\"Menu principal\"><div class=\"cn-nav-secoes\"><a href=\"/noticias/\">Notícias</a><a href=\"/enquetes/\">Enquetes</a><a href=\"/postes/\">Mapa dos Postes</a></div><div class=\"cn-nav-links\"><a href=\"/avisos/\">Notificações</a><a href=\"/sugerir/\">Sugerir tema</a><a href=\"https://www.instagram.com/coelhonetando/\">Instagram</a><a href=\"/instalar/\" class=\"cn-install-link\" data-cn-install-site>Instalar app</a></div></nav><details class=\"cn-mobile-menu\"><summary><span class=\"cn-menu-icon\" aria-hidden=\"true\"></span><span>Menu</span></summary><nav class=\"cn-site-nav cn-nav-mobile\" aria-label=\"Menu principal\"><div class=\"cn-nav-secoes\"><a href=\"/noticias/\">Notícias</a><a href=\"/enquetes/\">Enquetes</a><a href=\"/postes/\">Mapa dos Postes</a></div><div class=\"cn-nav-links\"><a href=\"/avisos/\">Notificações</a><a href=\"/sugerir/\">Sugerir tema</a><a href=\"https://www.instagram.com/coelhonetando/\">Instagram</a><a href=\"/instalar/\" class=\"cn-install-link\" data-cn-install-site>Instalar app</a></div></nav></details></div></header>";
  const updated = template.content.firstElementChild;
  const pathname = location.pathname;
  const active = pathname.startsWith('/noticias/') ? '/noticias/' : pathname;
  for (const a of updated.querySelectorAll('nav a')) {
    if (a.getAttribute('href') === active)
      a.setAttribute('aria-current', pathname === active ? 'page' : 'location');
  }
  if (window.matchMedia('(display-mode: standalone)').matches || navigator.standalone === true)
    updated.querySelectorAll('[data-cn-install-site]').forEach(install => { install.hidden = true; });
  old.replaceWith(updated);
  document.dispatchEvent(new Event('cn:nav-ready'));
})();

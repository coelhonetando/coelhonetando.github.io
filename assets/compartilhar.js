(() => {
  "use strict";
  if (document.querySelector("style[data-cn-share]")) return;
  const style = document.createElement("style");
  style.setAttribute("data-cn-share", "");
  style.textContent = `
  nav a[data-cn-section]{display:inline-flex;align-items:center;justify-content:center;border:1px solid #6c6c6c;border-radius:9px;min-height:40px;padding:7px 10px!important;font-weight:750;white-space:nowrap}
  nav a[data-cn-section]:not([aria-current]){background:transparent!important;color:#fff!important}
  nav a[data-cn-section][aria-current]{background:#ffd32a!important;color:#171717!important;border-color:#ffd32a}
  nav a[data-cn-section]:focus-visible{outline:2px solid white;outline-offset:3px}
  .cn-share{margin:16px 0 0;font-size:14px}
  .cn-share-label{display:block;font-weight:750;color:#42474e;margin-bottom:6px}
  .cn-share-options{display:flex;flex-wrap:wrap;gap:8px;margin:0;align-items:center}
  .cn-share-options>a,.cn-share-options>button{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;margin:0;padding:0;border:1px solid #c8cbd1;border-radius:50%;color:#202124;background:#fff;text-decoration:none;cursor:pointer}
  .cn-share-options svg{width:21px;height:21px;display:block}
  .cn-share-options [data-icon=wa]{background:#e8f7ee;color:#146035;border-color:#a9d9bd}
  .cn-share-options [data-icon=ig]{background:#fceef6;color:#a01e61;border-color:#ecc9dd}
  .cn-share-options [data-icon=fb],.cn-share-options [data-icon=tg]{background:#eff6ff;color:#15569d;border-color:#c7daf1}
  .cn-share a:focus-visible,.cn-share button:focus-visible{outline:3px solid #3974d4;outline-offset:3px}
  .cn-share p{margin:.55rem 0;color:#515761;font-size:14px}
  .cn-share p:empty{display:none}
  article.cn-target{outline:3px solid #dba400;outline-offset:2px;scroll-margin-top:14px}
  `;
  document.head.append(style);
  const inPolls = /^\/enquetes(?:\/|$)/.test(location.pathname);
  const inNews = /^\/noticias(?:\/|$)/.test(location.pathname) || location.pathname === "/";
  for (const link of document.querySelectorAll('header nav a[href="/noticias/"], header nav a[href="/enquetes/"]')) {
    const isPoll = link.getAttribute("href") === "/enquetes/";
    link.setAttribute("data-cn-section", isPoll ? "enquetes" : "noticias");
    if (isPoll ? inPolls : inNews) link.setAttribute("aria-current", location.pathname === link.getAttribute("href") ? "page" : "location");
    else link.removeAttribute("aria-current");
  }
  const node = (tag, text, className) => {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (className) el.className = className;
    return el;
  };
  const origin = location.origin;
  const codeValid = (code) => /^[A-Za-z0-9_-]{1,64}$/.test(code);
  const originalUrl = (value) => /^https:\/\/www\.instagram\.com\/(?:p|reel|tv)\/[A-Za-z0-9_-]+\/?$/.test(value);
  const postLink = (code) => new URL("/noticias/materia/" + encodeURIComponent(code) + "/", origin).href;
  function external(label, href) {
    const link = node("a", label);
    link.href = href;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    return link;
  }
  const icons = {
    wa: '<path d="M20.4 3.5a10.5 10.5 0 0 0-16.5 12.6L2.5 22l6-1.5A10.5 10.5 0 0 0 20.4 3.5z" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8.3 7.1c-.6.1-1.2.7-1.2 1.6 0 2.9 3.8 6.9 6.8 7.4.9.2 1.8-.1 2.3-.9l.3-.8c.1-.3 0-.5-.3-.7l-2.2-1c-.3-.2-.5-.1-.7.2l-.7.9c-.2.2-.4.2-.7 0-1.2-.6-2.2-1.5-2.8-2.6-.2-.3-.2-.5 0-.7l.6-.7c.2-.2.2-.5.1-.7l-.8-1.7c-.2-.3-.3-.4-.7-.4z"/>',
    ig: '<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.5" cy="6.8" r="1.2"/>',
    fb: '<path d="M14 22v-9h3l.5-3H14V8.4c0-.9.3-1.4 1.5-1.4H18V4.1c-.5-.1-1.6-.2-2.5-.2-2.8 0-4.6 1.6-4.6 4.5V10H8v3h2.9v9z"/>',
    tg: '<path d="M21.7 4.3c.6-.2 1 .2.8.9l-3 14.2c-.2.9-.7 1.1-1.5.6l-4.6-3.4-2.2 2.1c-.3.3-.6.4-1 .4l.3-4.7 8.5-7.7c.4-.3-.1-.5-.5-.2l-10.5 6.6-4.5-1.4c-1-.3-1-1 .2-1.4z"/>',
    share: '<path d="M7 12l10-6M7 12l10 6" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="5.5" cy="12" r="3"/><circle cx="18" cy="5.5" r="3"/><circle cx="18" cy="18.5" r="3"/>',
    copy: '<rect x="8" y="8" width="12" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M16 6V5a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2" fill="none" stroke="currentColor" stroke-width="2"/>'
  };
  function icon(element, type, label) {
    element.innerHTML = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false">' + icons[type] + '</svg>';
    element.dataset.icon = type;
    element.title = label;
    element.setAttribute("aria-label", label);
    return element;
  }
  function addShare(parent, title, url, instagram, label) {
    const details = node("div", "", "cn-share");
    details.setAttribute("role", "group");
    details.setAttribute("aria-label", label);
    const summary = node("span", "Compartilhar", "cn-share-label");
    const options = node("div", "", "cn-share-options");
    const status = node("p");
    status.setAttribute("role", "status");
    options.append(icon(external("", "https://wa.me/?text=" + encodeURIComponent(title + "\n" + url)), "wa", "WhatsApp"));
    if (originalUrl(instagram)) {
      options.append(icon(external("", instagram), "ig", "Instagram: abrir publicação original"));
    }
    options.append(icon(external("", "https://www.facebook.com/sharer/sharer.php?u=" + encodeURIComponent(url)), "fb", "Facebook"));
    options.append(icon(external("", "https://t.me/share/url?url=" + encodeURIComponent(url) + "&text=" + encodeURIComponent(title)), "tg", "Telegram"));
    async function copy(hint = "Link copiado.") {
      try {
        await navigator.clipboard.writeText(url);
        status.textContent = hint;
      } catch {
        window.prompt("Copie o link para compartilhar:", url);
      }
    }
    if (!originalUrl(instagram)) {
      const ig = icon(node("button"), "ig", "Instagram: copiar link");
      ig.type = "button";
      ig.addEventListener("click", () => copy("Link copiado. Cole numa mensagem ou no adesivo de link do Story do Instagram."));
      options.append(ig);
    }
    if (typeof navigator.share === "function") {
      const native = icon(node("button"), "share", "Mais aplicativos");
      native.type = "button";
      native.addEventListener("click", async () => {
        try { await navigator.share({title, url}); }
        catch (error) { if (error.name !== "AbortError") await copy(); }
      });
      options.append(native);
    }
    const copyButton = icon(node("button"), "copy", "Copiar link");
    copyButton.type = "button";
    copyButton.addEventListener("click", () => copy());
    options.append(copyButton);
    details.prepend(summary, options);
    details.append(status);
    parent.append(details);
  }
  const entry = document.querySelector("[data-cn-share-page]");
  if (entry) {
    const url = new URL(entry.dataset.cnSharePage, origin).href;
    addShare(entry, entry.dataset.cnShareTitle || "Coelhonetando", url, "", "Compartilhar página");
  }
  const cards = [...document.querySelectorAll("#posts article[id]")];
  for (const card of cards) {
    if (!codeValid(card.id)) continue;
    const heading = card.querySelector("h2");
    const title = (heading?.textContent?.trim() || "Publicação do Coelhonetando").slice(0, 160);
    const source = [...card.querySelectorAll("a[href]")].find((a) => originalUrl(a.href));
    addShare(card, title, postLink(card.id), source?.href || "", "Compartilhar notícia");
  }
  const requested = new URLSearchParams(location.search).get("post");
  if (!requested || !codeValid(requested) || !location.pathname.startsWith("/noticias/")) return;
  const show = (card) => {
    card.classList.add("cn-target");
    card.setAttribute("tabindex", "-1");
    card.focus({preventScroll: true});
    card.scrollIntoView({block: "start"});
  };
  const current = cards.find((card) => card.id === requested);
  if (current) return show(current);
  if (location.pathname !== "/noticias/" && location.pathname !== "/noticias/index.html") return;
  fetch("/noticias/posts.json", {cache: "no-cache"})
    .then((response) => {
      if (!response.ok) throw new Error("Não foi possível localizar a notícia.");
      return response.json();
    })
    .then((posts) => {
      const index = posts.findIndex((post) => typeof post.url === "string" && post.url.replace(/\/$/, "").split("/").pop() === requested);
      if (index < 10) throw new Error("Notícia não encontrada nesta página. Confira as publicações mais recentes abaixo.");
      const target = new URL("/noticias/pagina-" + (Math.floor(index / 10) + 1) + ".html", origin);
      target.searchParams.set("post", requested);
      location.replace(target.href);
    })
    .catch((error) => {
      const status = document.getElementById("status");
      if (status) status.textContent = error.message;
    });
})();
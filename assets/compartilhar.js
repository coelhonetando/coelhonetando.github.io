(() => {
  "use strict";
  // Também cobre páginas de matérias geradas e botões adicionados depois.
  if (!document.querySelector('script[src^="/assets/instagram-links.js"]')) {
    const appLinks = document.createElement("script");
    appLinks.src = "/assets/instagram-links.js?v=1";
    document.head.append(appLinks);
  }
  // Mantém o mesmo menu nas matérias e nas páginas antigas do arquivo.
  if (location.pathname.startsWith('/noticias/') && !document.querySelector('header[data-cn-menu="3"],script[data-cn-menu-loader]')) {
    const menu = document.createElement('script');
    menu.src = '/assets/navegacao.js?v=4';
    menu.setAttribute('data-cn-menu-loader', '');
    document.head.append(menu);
  }
  if (document.querySelector("style[data-cn-share]")) return;
  if (location.pathname.startsWith("/noticias/materia/") && !document.querySelector('link[href^="/assets/noticias.css"]')) {
    const editorial = document.createElement("link");
    editorial.rel = "stylesheet";
    editorial.href = "/assets/noticias.css?v=2";
    document.head.append(editorial);
  }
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
  nav.cn-pagination{display:block;margin:24px 0 4px;padding:16px 0 0;border-top:1px solid #d8dce0;color:#202124}
  .cn-pagination-controls,.cn-pagination-pages{display:flex;align-items:center;flex-wrap:wrap;gap:6px}
  .cn-pagination-controls{justify-content:space-between;row-gap:10px}
  .cn-pagination-pages{list-style:none;margin:10px 0 0;padding:0}
  .cn-pagination-pages li{display:flex;align-items:center}
  nav.cn-pagination a,.cn-pagination-current,.cn-pagination-disabled{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:6px 9px;border:1px solid #cdd2d8;border-radius:6px;background:#fff;color:#163e6d;text-decoration:none;font-size:14px;font-weight:650}
  .cn-pagination-current{background:#ffd32a;border-color:#d9a900;color:#171717}
  .cn-pagination-disabled{color:#555b64;background:#eceff2}
  .cn-pagination-status,.cn-pagination-more{font-size:14px;font-weight:600;color:#50565d}
  .cn-pagination-more{padding-inline:2px}
  nav.cn-pagination a:hover{border-color:#174780;text-decoration:underline}
  nav.cn-pagination a:focus-visible{outline:2px solid #174780;outline-offset:2px}
  .cn-view-choice{font:inherit;color:#202124;background:#fff;border:1px solid #d8dadd;border-radius:14px;padding:20px;max-width:min(420px,calc(100vw - 28px));width:420px;box-shadow:0 12px 42px #0003}
  .cn-view-choice::backdrop{background:rgb(0 0 0 / 58%)}
  .cn-view-choice h2{font-size:1.25rem;line-height:1.3;margin:0 0 14px}
  .cn-choice-links{display:grid;gap:8px}
  .cn-choice-links>a,.cn-choice-links>button{display:flex;align-items:center;justify-content:center;padding:8px 12px;min-height:44px;width:100%;border:1px solid #c9cbd0;border-radius:7px;background:white;color:#171717;text-decoration:none;text-align:center;cursor:pointer;font:inherit;font-weight:700}
  .cn-choice-links>button[data-cn-stay]{background:#ffd32a;border-color:#ffd32a}
  .cn-choice-links>button[data-cn-dismiss]{font-weight:500;border-color:transparent}
  .cn-choice-links>a:focus-visible,.cn-choice-links>button:focus-visible{outline:2px solid #24549a;outline-offset:2px}
  article.cn-target{outline:3px solid #dba400;outline-offset:2px;scroll-margin-top:14px}

  main.cn-article-main{width:min(100%,860px);max-width:none;padding:clamp(10px,3vw,26px)}
  .cn-article-main article{padding:clamp(14px,3.5vw,30px);min-width:0}
  .cn-article-main h2{line-height:1.2;letter-spacing:-.02em;margin:8px 0 18px}
  .cn-article-main article>h2,.cn-article-main article>h2:focus{outline:none;border:0;box-shadow:none}
  .cn-article-main .foto{display:block;width:auto;height:auto;max-width:100%;max-height:min(72vh,710px);object-fit:contain;margin:0 auto}
  .cn-article-main .cn-cover-button{display:flex;flex-direction:column;align-items:center;gap:8px;width:100%;margin:0 0 14px;padding:0;box-sizing:border-box;border:0;border-radius:0;background:transparent;color:#293544;font:inherit;cursor:zoom-in}
  .cn-cover-button:hover .cn-cover-hint{text-decoration:underline}
  .cn-cover-button:focus-visible,.cn-image-viewer button:focus-visible{outline:3px solid #4b87d8;outline-offset:3px}
  .cn-cover-hint{font-size:.85rem;font-weight:650}
  .cn-article-main details.media{margin:12px 0;min-width:0}
  .cn-article-main details.media summary{padding:10px 12px;min-height:44px;border:1px solid #e1e4e8;border-radius:9px;color:#24487a;background:#fff;font-weight:650}
  .cn-article-main details.media iframe{display:block;width:100%;max-width:min(100%,540px);margin:10px auto 0;border:0}
  .cn-image-viewer{box-sizing:border-box;padding:12px;max-width:calc(100vw - 16px);width:min(910px,calc(100vw - 16px));max-height:calc(100vh - 20px);max-height:calc(100dvh - 20px);overflow:auto;overscroll-behavior:contain;border:1px solid #323844;border-radius:14px;background:#17191d;color:#fff;box-shadow:0 18px 66px #0007}
  .cn-image-viewer::backdrop{background:rgb(8 10 16 / 79%)}
  .cn-image-viewer-bar{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 10px}
  .cn-image-viewer-bar h2{font:inherit;font-size:1rem;line-height:1.35;font-weight:700;min-width:0;margin:0;overflow-wrap:anywhere}
  .cn-image-viewer-bar button{min-width:44px;min-height:44px;border:1px solid #565c66;border-radius:9px;background:#262931;color:#fff;padding:8px 12px;font:inherit;font-weight:650;white-space:nowrap;cursor:pointer}
  .cn-image-viewer img{display:block;width:100%;height:auto;max-height:min(79vh,780px);max-height:min(79dvh,780px);object-fit:contain;border-radius:9px;background:#111318}
  @media(max-width:420px){.cn-article-main .cn-cover-button{padding:0}.cn-image-viewer{padding:8px}.cn-image-viewer-bar h2{font-size:.88rem}}
  `;
  document.head.append(style);
  const inPolls = /^\/enquetes(?:\/|$)/.test(location.pathname);
  const inNews = /^\/noticias(?:\/|$)/.test(location.pathname) || location.pathname === "/";
  for (const link of document.querySelectorAll('header nav a[href="/noticias/"], header nav a[href="/enquetes/"]')) {
    if (link.closest(".cn-site-nav")) continue;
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
  // Por convenção, apenas artes integrais entram na visualização de imagens.
  const fullCoverPath = (code) => "/noticias/capas/" + encodeURIComponent(code) + "-integral.jpg";
  const originalUrl = (value) => /^https:\/\/www\.instagram\.com\/(?:p|reel|tv)\/[A-Za-z0-9_-]+\/?$/.test(value);
  // Versiona somente a URL compartilhada para evitar miniaturas antigas em cache.
  const postLink = (code) => new URL("/noticias/materia/" + encodeURIComponent(code) +
    "/?ver=3", origin).href;
  const plain = (value) => (value || "").replace(/\s+/g, " ").trim();
  function shorten(value, length) {
    const clean = plain(value);
    if (clean.length <= length) return clean;
    const boundary = clean.lastIndexOf(" ", length - 1);
    return clean.slice(0, boundary > length / 2 ? boundary : length - 1) + "…";
  }
  function shareCopy(card, fallback) {
    const paragraphs = (card.querySelector("p.caption")?.textContent || "")
      .split(/\n\s*\n/).map(plain).filter(p =>
        p && !/^(#|fonte[s]?:|cr[ée]dito[s]?:|foto[s]?:|v[íi]deo:)/i.test(p));
    const title = card.dataset.cnShareTitle || shorten(fallback, 115);
    const next = paragraphs.flatMap(p => p.split(/(?<=[.!?])\s+/))
      .filter(sentence => sentence && !plain(title).replace(/…$/, "").includes(sentence)
        && !sentence.startsWith(plain(title).replace(/…$/, "")));
    const summary = card.dataset.cnShareSummary || shorten(next.slice(0, 2).join(" "), 200);
    return {title, summary};
  }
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
  function addShare(parent, title, url, instagram, label, compact = false, description = "") {
    const message = [...new Set([plain(title), plain(description)].filter(Boolean))].join("\n\n");
    const details = node("div", "", "cn-share");
    details.setAttribute("role", "group");
    details.setAttribute("aria-label", label);
    const summary = node("span", "Compartilhar", "cn-share-label");
    const options = node("div", "", "cn-share-options");
    const status = node("p");
    status.setAttribute("role", "status");
    options.append(icon(external("", "https://wa.me/?text=" + encodeURIComponent(message + "\n\n" + url)), "wa", "WhatsApp"));
    if (originalUrl(instagram)) {
      options.append(icon(external("", instagram), "ig", "Instagram: abrir publicação original"));
    }
    options.append(icon(external("", "https://www.facebook.com/sharer/sharer.php?u=" + encodeURIComponent(url)), "fb", "Facebook"));
    options.append(icon(external("", "https://t.me/share/url?url=" + encodeURIComponent(url) + "&text=" + encodeURIComponent(message)), "tg", "Telegram"));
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
        try { await navigator.share({title, text: message, url}); }
        catch (error) { if (error.name !== "AbortError") await copy(); }
      });
      options.append(native);
    }
    const copyButton = icon(node("button"), "copy", "Copiar link");
    copyButton.type = "button";
    copyButton.addEventListener("click", () => copy());
    options.append(copyButton);
    if (compact) {
      const fold = node("details", "", "cn-news-compact");
      fold.append(node("summary", "Compartilhar"), options, status);
      details.append(fold);
    } else {
      details.prepend(summary, options);
      details.append(status);
    }
    parent.append(details);
  }
  const list = document.querySelector("main.cn-news-index");
  if (list && /^\/noticias\/(?:index\.html)?$/.test(location.pathname)) list.setAttribute("data-cn-first", "");
  const entry = document.querySelector("[data-cn-share-page]");
  if (entry) {
    const url = new URL(entry.dataset.cnSharePage, origin).href;
    const shareUrl = new URL(url);
    const article = shareUrl.pathname.startsWith("/noticias/materia/");
    if (article) shareUrl.searchParams.set("ver", "3");
    const description = entry.dataset.cnShareSummary ||
      (article ? document.querySelector('meta[property="og:description"]')?.content || "" : "");
    addShare(entry, entry.dataset.cnShareTitle || "Coelhonetando", shareUrl.href, "", "Compartilhar página", !!list, description);
    const status = list?.querySelector("#status");
    if (status && status.parentElement === entry.parentElement) entry.parentElement.prepend(status);
  }
  const cards = [...document.querySelectorAll("#posts article[id]")];
  for (const card of cards) {
    if (!codeValid(card.id)) continue;
    const heading = card.querySelector("h2");
    const {title, summary: shareSummary} = shareCopy(card, heading?.textContent || "Publicação do Coelhonetando");
    const source = [...card.querySelectorAll("a[href]")].find((a) => originalUrl(a.href));
    if (list && heading && source) {
      heading.classList.add("cn-news-title");
      const link = node("a", heading.textContent);
      link.href = postLink(card.id);
      const caption = card.querySelector("p.caption");
      const paras = (caption?.textContent || "").trim().split(/\n+/).map(t => t.trim()).filter(Boolean);
      const normal = t => t.replace(/\s+/g, " ").trim();
      const fullTitle = normal(heading.textContent);
      const readable = paras.find(p => normal(p) !== fullTitle && !/^(#|fonte:|cr[ée]dito[s]?:|v[íi]deo:|stories:)/i.test(p));
      const excerpt = node("p", readable || "", "cn-news-excerpt");
      if (readable) heading.after(excerpt);
      heading.replaceChildren(link);
      const fold = node("details", "", "cn-news-compact");
      fold.append(node("summary", "Mídia e fontes"));
      for (const item of [...card.children]) {
        if (item === heading || item === excerpt || item.matches("small")) continue;
        fold.append(item);
      }
      const actions = node("div", "", "cn-news-card-actions");
      const open = node("a", "Ler matéria", "cn-news-open");
      open.href = link.href;
      actions.append(open, fold);
      card.append(actions);
      addShare(actions, title, link.href, source.href, "Compartilhar notícia", true, shareSummary);
      const thumb = node("a", "", "cn-news-thumb");
      thumb.href = link.href;
      thumb.setAttribute("aria-label", heading.textContent.trim());
      const preview = node("img");
      preview.alt = "";
      preview.loading = "lazy";
      preview.decoding = "async";
      preview.width = 96;
      preview.height = 96;
      preview.addEventListener("error", () => thumb.remove(), {once: true});
      thumb.append(preview);
      card.prepend(thumb);
      preview.src = "/noticias/capas/" + encodeURIComponent(card.id) + ".jpg";
    } else {
      addShare(card, title, postLink(card.id), source?.href || "", "Compartilhar notícia", false, shareSummary);
    }
  }
  function enhanceArticleImages() {
    if (!/^\/noticias\/materia\/[A-Za-z0-9_-]{1,64}\//.test(location.pathname)) return;
    const main = document.querySelector("main");
    if (!main) return;
    main.classList.add("cn-article-main");
    for (const article of main.querySelectorAll("article[id]")) {
      if (!codeValid(article.id)) continue;
      const fullPath = fullCoverPath(article.id);
      const apiPath = fullPath.replace(/-integral\.jpg$/, "-original-api.jpg");
      const heading = article.querySelector("h2");
      if (!heading) continue;
      const supplied = article.querySelector("img.foto");
      const suppliedPath = supplied?.getAttribute("src");
      const allowed = [fullPath, apiPath];
      const candidates = (allowed.includes(suppliedPath)
        ? [suppliedPath, ...allowed.filter(path => path !== suppliedPath)]
        : allowed);
      // Mantém a prévia enquanto a capa inteira não estiver disponível.
      const preview = !allowed.includes(suppliedPath) ? supplied : null;
      if (preview) {
        preview.alt = "Prévia da publicação no Instagram";
        preview.addEventListener("error", () => preview.remove(), {once: true});
        if (preview.complete && !preview.naturalWidth) preview.remove();
      } else if (supplied) {
        supplied.remove();
      }
      function tryCover(index) {
        const url = candidates[index];
        if (!url) {
          if (preview || supplied) return;
          const fallback = node("img", "", "foto");
          fallback.alt = "Prévia da publicação no Instagram";
          fallback.decoding = "async";
          fallback.addEventListener("load", () => heading.after(fallback), {once: true});
          fallback.src = "/noticias/capas/" + encodeURIComponent(article.id) + ".jpg";
          return;
        }
        const image = node("img", "", "foto");
        image.alt = "Arte da notícia publicada pelo Coelhonetando";
        image.decoding = "async";
        image.addEventListener("load", () => {
          if (preview?.isConnected) preview.replaceWith(image);
          else heading.after(image);
          mountCover(image);
        }, {once: true});
        image.addEventListener("error", () => tryCover(index + 1), {once: true});
        image.src = url;
      }
      tryCover(0);
    }
    function mountCover(image) {
      if (!window.HTMLDialogElement?.prototype.showModal) return;
      const trigger = node("button", "", "cn-cover-button");
      trigger.type = "button";
      trigger.setAttribute("aria-haspopup", "dialog");
      trigger.setAttribute("aria-label", "Ampliar imagem da notícia");
      image.replaceWith(trigger);
      trigger.append(image, node("span", "Ampliar imagem", "cn-cover-hint"));
      trigger.addEventListener("click", () => {
        const dialog = node("dialog", "", "cn-image-viewer");
        const bar = node("div", "", "cn-image-viewer-bar");
        const title = node("h2", "Imagem da notícia");
        title.id = "cn-image-viewer-title";
        dialog.setAttribute("aria-labelledby", title.id);
        const close = node("button", "Fechar ×");
        close.type = "button";
        close.autofocus = true;
        close.setAttribute("aria-label", "Fechar imagem");
        const full = node("img");
        full.src = image.currentSrc || image.src;
        full.alt = image.alt || "Imagem da notícia";
        close.addEventListener("click", () => dialog.close());
        dialog.addEventListener("click", event => {
          if (event.target !== dialog) return;
          const box = dialog.getBoundingClientRect();
          if (event.clientX < box.left || event.clientX > box.right ||
              event.clientY < box.top || event.clientY > box.bottom) dialog.close();
        });
        dialog.addEventListener("close", () => {
          dialog.remove();
          trigger.focus({preventScroll: true});
        }, {once: true});
        bar.append(title, close);
        dialog.append(bar, full);
        document.body.append(dialog);
        dialog.showModal();
      });
    }
  }
  enhanceArticleImages();
  // A prévia do WhatsApp abre a URL; a escolha aparece no próprio portal.
  function offerArticleDestination() {
    const match = /^\/noticias\/materia\/([A-Za-z0-9_-]{1,64})\/(?:index\.html)?$/.exec(location.pathname);
    if (!match || !window.HTMLDialogElement?.prototype.showModal) return;
    if (document.getElementById("cn-article-choice") || location.hash === "#publicacao") return;
    const article = document.getElementById(match[1]);
    const original = article && [...article.querySelectorAll("a[href]")].find((a) =>
      originalUrl(a.href) && new URL(a.href).pathname.replace(/\/$/, "").split("/").pop() === match[1]);
    if (!original) return;
    const dialog = node("dialog", "", "cn-view-choice");
    const title = node("h2", "Onde você quer ver?");
    title.id = "cn-view-choice-title";
    dialog.setAttribute("aria-labelledby", title.id);
    const controls = node("div", "", "cn-choice-links");
    const stay = node("button", "Ver no site");
    stay.type = "button";
    stay.dataset.cnStay = "";
    stay.autofocus = true;
    const instagram = node("a", "Ver no Instagram");
    instagram.href = original.href;
    const close = node("button", "Fechar opções");
    close.type = "button";
    close.dataset.cnDismiss = "";
    stay.addEventListener("click", () => dialog.close());
    close.addEventListener("click", () => dialog.close());
    dialog.addEventListener("close", () => {
      const heading = article.querySelector("h2");
      heading?.setAttribute("tabindex", "-1");
      heading?.focus({preventScroll: true});
      dialog.remove();
    }, {once: true});
    controls.append(stay, instagram, close);
    dialog.append(title, controls);
    document.body.append(dialog);
    dialog.showModal();
  }
  offerArticleDestination();
  function enhancePagination() {
    const old = document.querySelector("main > section#posts")?.nextElementSibling;
    if (!old?.matches("p")) return;
    const children = [...old.children];
    const values = children.map(el => Number(el.textContent.trim()));
    if (values.length < 2 || !values.every((n, i) => n === i + 1)) return;
    const pos = children.findIndex(el => el.matches("strong"));
    if (pos < 0 || children.some((el, i) => i !== pos &&
        (!el.matches("a[href]") || new URL(el.href).origin !== origin))) return;
    const current = pos + 1;
    const last = values.length;
    const nav = node("nav", "", "cn-pagination");
    nav.setAttribute("aria-label", "Paginação das notícias");
    function control(value, label, rel) {
      if (value < 1 || value > last) return node("span", label, "cn-pagination-disabled");
      const link = node("a", label);
      link.href = children[value - 1].href;
      if (rel) link.rel = rel;
      return link;
    }
    const controls = node("div", "", "cn-pagination-controls");
    controls.append(control(current - 1, "‹ Anterior", "prev"),
      node("span", "Página " + current + " de " + last, "cn-pagination-status"),
      control(current + 1, "Próxima ›", "next"));
    const list = node("ul", "", "cn-pagination-pages");
    const visible = [...new Set([1, current - 1, current, current + 1, last]
      .filter(n => n >= 1 && n <= last))].sort((a,b) => a-b);
    let prev = 0;
    for (const value of visible) {
      if (value - prev > 1) {
        const dots = node("li", "…", "cn-pagination-more");
        dots.setAttribute("aria-hidden", "true");
        list.append(dots);
      }
      const li = node("li");
      if (value === current) {
        const active = node("span", String(value), "cn-pagination-current");
        active.setAttribute("aria-current", "page");
        active.setAttribute("aria-label", "Página " + value + ", atual");
        li.append(active);
      } else {
        const link = control(value, String(value));
        link.setAttribute("aria-label", "Página " + value);
        li.append(link);
      }
      list.append(li);
      prev = value;
    }
    nav.append(controls, list);
    old.replaceWith(nav);
  }
  enhancePagination();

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
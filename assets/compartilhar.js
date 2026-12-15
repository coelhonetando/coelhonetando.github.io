(() => {
  "use strict";
  if (document.querySelector("style[data-cn-share]")) return;
  const style = document.createElement("style");
  style.setAttribute("data-cn-share", "");
  style.textContent = `
  .cn-share{margin:16px 0 0;font-size:14px}
  .cn-share>summary{display:list-item;width:fit-content;border:1px solid #c8cbd1;border-radius:9px;padding:8px 13px;color:#202124;background:#fff;font-weight:700;cursor:pointer}
  .cn-share-options{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0}
  .cn-share-options>a,.cn-share-options>button{display:inline-flex;align-items:center;min-height:44px;text-align:left;padding:8px 12px;border:1px solid #c8cbd1;border-radius:8px;color:#202124;background:#fff;font:inherit;text-decoration:none;cursor:pointer}
  .cn-share-options>a:first-child{background:#e8f7ee;color:#145b32;border-color:#b4ddc4;font-weight:700}
  .cn-share summary:focus-visible,.cn-share a:focus-visible,.cn-share button:focus-visible,.cn-top-button:focus-visible{outline:3px solid #3974d4;outline-offset:3px}
  .cn-share p{margin:.55rem 0;color:#515761;font-size:14px}
  .cn-share p:empty{display:none}
  article.cn-target{outline:3px solid #dba400;outline-offset:2px;scroll-margin-top:14px}
  `;
  document.head.append(style);
  const node = (tag, text, className) => {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (className) el.className = className;
    return el;
  };
  const origin = location.origin;
  const codeValid = (code) => /^[A-Za-z0-9_-]{1,64}$/.test(code);
  const originalUrl = (value) => /^https:\/\/www\.instagram\.com\/(?:p|reel|tv)\/[A-Za-z0-9_-]+\/?$/.test(value);
  const postLink = (code) => new URL("/noticias/?post=" + encodeURIComponent(code), origin).href;
  function external(label, href) {
    const link = node("a", label);
    link.href = href;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    return link;
  }
  function addShare(parent, title, url, instagram, label) {
    const details = node("details", "", "cn-share");
    const summary = node("summary", label);
    const options = node("div", "", "cn-share-options");
    const status = node("p");
    status.setAttribute("role", "status");
    options.append(external("WhatsApp", "https://wa.me/?text=" + encodeURIComponent(title + "\n" + url)));
    if (originalUrl(instagram)) {
      options.append(external("Instagram · abrir original", instagram));
    }
    options.append(external("Facebook", "https://www.facebook.com/sharer/sharer.php?u=" + encodeURIComponent(url)));
    options.append(external("Telegram", "https://t.me/share/url?url=" + encodeURIComponent(url) + "&text=" + encodeURIComponent(title)));
    async function copy(hint = "Link copiado.") {
      try {
        await navigator.clipboard.writeText(url);
        status.textContent = hint;
      } catch {
        window.prompt("Copie o link para compartilhar:", url);
      }
    }
    if (!originalUrl(instagram)) {
      const ig = node("button", "Instagram · copiar link");
      ig.type = "button";
      ig.addEventListener("click", () => copy("Link copiado. Cole numa mensagem ou no adesivo de link do Story do Instagram."));
      options.append(ig);
    } else {
      const tip = node("p", "No Instagram, abra o post e toque no aviãozinho para compartilhar.");
      details.append(tip);
    }
    if (typeof navigator.share === "function") {
      const native = node("button", "Mais apps");
      native.type = "button";
      native.addEventListener("click", async () => {
        try { await navigator.share({title, url}); }
        catch (error) { if (error.name !== "AbortError") await copy(); }
      });
      options.append(native);
    }
    const copyButton = node("button", "Copiar link");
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
/* Manchete principal: apenas arquivo integral. A miniatura .jpg pode vir recortada de origem. */
(() => {
  if (!/^\/noticias\/(?:index\.html)?$/.test(location.pathname)) return;
  const main = document.querySelector("main.cn-news-index");
  const lead = main?.querySelector(".cn-portal-lead");
  const feed = main?.querySelector("#posts");
  if (!lead || !feed) return;
  const popular = main.querySelector("#cn-destaque");
  if (popular) main.append(popular);
  const candidates = [...feed.children].slice(0, 5);
  function promote(index) {
    const card = candidates[index];
    if (!card) return;
    const heading = card.querySelector(".cn-news-title a");
    if (!/^[A-Za-z0-9_-]{1,64}$/.test(card.id) || !heading ||
        /publica[çc][aã]o do instagram/i.test(heading.textContent)) {
      promote(index + 1);
      return;
    }
    const image = new Image();
    image.alt = "";
    image.decoding = "async";
    image.addEventListener("error", () => promote(index + 1), {once:true});
    image.addEventListener("load", () => {
      if (!image.naturalWidth || !image.naturalHeight) {
        promote(index + 1);
        return;
      }
      image.width = image.naturalWidth;
      image.height = image.naturalHeight;
      const cover = document.createElement("a");
      cover.className = "cn-news-thumb";
      cover.href = heading.href;
      cover.setAttribute("aria-label", heading.textContent.trim());
      cover.append(image);
      card.querySelector(".cn-news-thumb")?.remove();
      card.prepend(cover);
      card.classList.add("cn-portal-cover");
      lead.append(card);
      lead.hidden = false;
    }, {once:true});
    image.src = "/noticias/capas/" + card.id + "-integral.jpg";
  }
  promote(0);
})();

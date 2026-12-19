/* O primeiro artigo com manchete e capa vira a chamada principal. */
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
    const thumb = card.querySelector(".cn-news-thumb");
    const image = thumb?.querySelector("img");
    if (!heading || /publica[çc][aã]o do instagram/i.test(heading.textContent) || !image) {
      promote(index + 1);
      return;
    }
    function mount() {
      if (!image.naturalWidth || !thumb.isConnected) {
        promote(index + 1);
        return;
      }
      card.classList.add("cn-portal-cover");
      lead.append(card);
      lead.hidden = false;
    }
    image.loading = "eager";
    if (image.complete) mount();
    else {
      image.addEventListener("load", mount, {once:true});
      image.addEventListener("error", () => promote(index + 1), {once:true});
    }
  }
  promote(0);
})();

(() => {
  "use strict";
  if (!/^\/noticias\/materia\/[^/]+\/$/.test(location.pathname)) return;
  const article = document.querySelector("main article");
  const title = article?.querySelector("h1, h2");
  if (!title || article.querySelector(".cn-materia-musica")) return;
  const topic = title.textContent.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  if (/\b(luto|pesar|faleciment\w*|morre\w*|mort[eo]\w*|acidente\w*|furt\w*|roub\w*|resgat\w*|desaparec\w*|vitim\w*)\b/.test(topic)) return;

  const audio = document.createElement("audio");
  audio.preload = "none";
  audio.loop = true;
  audio.volume = 0.6;
  const control = document.createElement("div");
  control.className = "cn-materia-musica";
  const button = document.createElement("button");
  button.type = "button";
  const label = document.createElement("span");
  const icon = document.createElement("span");
  icon.setAttribute("aria-hidden", "true");
  icon.textContent = "♪";
  button.append(icon, label);
  const status = document.createElement("span");
  status.setAttribute("role", "status");
  status.className = "cn-materia-musica-status";
  control.append(button, status, audio);
  function render(active) { label.textContent = active ? "Pausar música" : "Ouvir música"; }
  function fail() { render(false); status.textContent = "Não foi possível tocar a música."; }
  let pending = false;
  button.addEventListener("click", async () => {
    if (pending || !audio.paused) { audio.pause(); return; }
    status.textContent = "";
    pending = true;
    if (!audio.getAttribute("src")) audio.src = "/assets/trilha-materia.mp3?v=1";
    try { await audio.play(); }
    catch (error) { if (error?.name !== "AbortError") fail(); }
    finally { pending = false; }
  });
  audio.addEventListener("playing", () => render(true));
  audio.addEventListener("pause", () => render(false));
  audio.addEventListener("error", fail);
  article.querySelectorAll("details.media").forEach(media => {
    media.addEventListener("toggle", () => { if (media.open) audio.pause(); });
  });
  document.addEventListener("visibilitychange", () => { if (document.hidden) audio.pause(); });
  window.addEventListener("pagehide", () => audio.pause());
  render(false);
  title.after(control);
})();

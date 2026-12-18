
(() => {
  const section = document.getElementById("cn-destaque");
  if (!section || !["/noticias/", "/noticias/index.html"].includes(location.pathname)) return;
  fetch("/noticias/destaque.json", {cache: "no-cache"}).then(response => {
    if (!response.ok) throw Error("destaque indisponível");
    return response.json();
  }).then(d => {
    const age = Date.now() - Date.parse(d.collected_at);
    if (!Number.isFinite(age) || age > 30 * 3600000 || age < -600000 ||
        !["likes", "views"].includes(d.metric) || !/^[A-Za-z0-9_-]{5,40}$/.test(d.code ?? "") ||
        typeof d.title !== "string" || !d.title.trim() || d.title.length > 200) return;
    const path = "/noticias/materia/" + d.code + "/";
    const card = document.createElement("article");
    card.setAttribute("data-destaque-instagram", "");
    const label = document.createElement("small");
    label.textContent = "⭐ Destaque do Instagram";
    const heading = document.createElement("h2"), title = document.createElement("a");
    title.href = path;
    title.textContent = d.title;
    heading.append(title);
    const reason = document.createElement("p");
    reason.textContent = (d.metric === "views" ? "Mais visto" : "Mais curtido") + " entre os posts publicados nos últimos 7 dias.";
    const read = document.createElement("a");
    read.href = path;
    read.textContent = "Ver publicação";
    card.append(label, heading, reason, read);
    section.replaceChildren(card);
  }).catch(() => {}); // mantém o destaque editorial se a coleta estiver indisponível
})();

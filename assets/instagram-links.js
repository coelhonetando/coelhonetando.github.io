(() => {
  "use strict";
  const root = document.documentElement;
  if (root.hasAttribute("data-cn-instagram-app-v2")) return;
  root.setAttribute("data-cn-instagram-app-v2", "");
  // Also prevent the older shared script from installing another listener.
  root.setAttribute("data-cn-instagram-ready", "");
  const ua = navigator.userAgent || "";
  const android = /\bAndroid\b/i.test(ua);
  const ios = /\b(?:iPhone|iPad|iPod)\b/i.test(ua) ||
    (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  if (!android && !ios) return;
  const notProfiles = new Set(["accounts","about","developer","direct","explore","reels","reel","p","stories","tv","web","share","linkshim","privacy","legal","api","oauth","help"]);
  function eligible(url) {
    if(url.protocol !== "https:" || url.username || url.password || url.port || url.hash === "#weblink") return false;
    if(/^(www\.)?ig\.me$/i.test(url.hostname)) return /^\/m\/[a-z0-9_.]{1,30}\/?$/i.test(url.pathname);
    if(!/^(www\.)?instagram\.com$/i.test(url.hostname)) return false;
    const profile = /^\/([a-z0-9_.]{1,30})\/?$/i.exec(url.pathname);
    return !!(profile && !notProfiles.has(profile[1].toLowerCase())) ||
      /^\/(?:p|reel|reels|tv|stories|direct|share)\/(?:[A-Za-z0-9_.-]+\/?)*$/i.test(url.pathname);
  }
  const here = new URL(location.href);
  if(here.searchParams.get("cn_ig_open")==="manual") {
    const notice=document.createElement("div");
    notice.setAttribute("role","status");
    notice.style.cssText="padding:12px 16px;background:#fff2c4;color:#171717;text-align:center;font:15px/1.5 system-ui";
    notice.textContent="Não foi possível abrir o Instagram. Abra o aplicativo no celular e procure o conteúdo ou perfil desejado.";
    document.body.prepend(notice);
    here.searchParams.delete("cn_ig_open");
    history.replaceState(null,"",here.pathname+here.search+here.hash);
  }
  document.addEventListener("click", event => {
    if(!event.isTrusted || event.defaultPrevented || event.button!==0 ||
       event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const a=event.target?.closest?.("a[href]");
    if(!a || a.hasAttribute("download") || a.hasAttribute("data-cn-web-only")) return;
    let url;
    try {url=new URL(a.href);} catch(_) {return;}
    if(!eligible(url))return;
    const target=a.getAttribute("target");
    if(android){
      // Explicit target works for Android Chrome, Samsung Internet and other
      // browsers that support intents, including compatible in-app browsers.
      // If the app cannot open, stay on Coelhonetando rather than sending the
      // visitor to an unwanted Instagram web-login page.
      const fallback=new URL(location.href);
      fallback.hash="";
      fallback.searchParams.set("cn_ig_open","manual");
      const host=/ig\.me$/i.test(url.hostname)?"ig.me":"www.instagram.com";
      const original=a.getAttribute("href");
      const native="intent://"+host+url.pathname+url.search+
        "#Intent;scheme=https;package=com.instagram.android;S.browser_fallback_url="+encodeURIComponent(fallback.href)+";end";
      a.setAttribute("href",native);a.setAttribute("target","_self");
      // Let the trusted anchor click navigate natively; restore the web URL
      // for copying, accessibility and the next interaction.
      setTimeout(()=>{if(a.getAttribute("href")===native)a.setAttribute("href",original);if(target===null)a.removeAttribute("target");else a.setAttribute("target",target);},0);
      return;
    }
    // iOS owns the universal-link decision; retain the official https URL
    // but never deliberately pop open a separate web tab.
    if(target==="_blank"){a.setAttribute("target","_self");setTimeout(()=>{if(a.getAttribute("target")==="_self")a.setAttribute("target",target);},0);}
  }, true);
})();

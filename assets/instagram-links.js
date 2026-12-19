(() => {
  "use strict";
  const root = document.documentElement;
  if (root.hasAttribute("data-cn-instagram-ready")) return;
  root.setAttribute("data-cn-instagram-ready", "");
  const ua = navigator.userAgent || "";
  const android = /\bAndroid\b/i.test(ua);
  const ios = /\b(?:iPhone|iPad|iPod)\b/i.test(ua) ||
    (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  if (!android && !ios) return;
  const chromeAndroid = android && /\bChrome\//i.test(ua) &&
    !/;\s*wv\b|\bVersion\/|\bInstagram\b|\bFBAN\b|\bFBAV\b|\bSamsungBrowser\/|\bEdgA\/|\bOPR\//i.test(ua);
  const notProfiles = new Set(["accounts","about","developer","direct","explore","reels","reel","p","stories","tv","web","share","linkshim","privacy","legal","api"]);

  document.addEventListener("click", event => {
    if (!event.isTrusted || event.defaultPrevented || event.button !== 0 ||
      event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const a = event.target?.closest?.("a[href]");
    if (!a || a.hasAttribute("download") || a.hasAttribute("data-cn-web-only")) return;
    let url;
    try { url = new URL(a.href); } catch (_) { return; }
    if (url.protocol !== "https:" || url.username || url.password || url.port ||
        !/^(www\.)?instagram\.com$/i.test(url.hostname) || url.hash === "#weblink") return;

    const profile = /^\/([a-z0-9_.]{1,30})\/?$/i.exec(url.pathname);
    const isProfile = profile && !notProfiles.has(profile[1].toLowerCase());
    const isPost = /^\/(?:p|reel|tv)\/[A-Za-z0-9_-]{1,64}\/?$/.test(url.pathname);
    if (!isPost && !isProfile) return;

    if (chromeAndroid) {
      // Chrome resolve o app no toque e usa o mesmo endereço se não o encontrar.
      const intent = "intent://www.instagram.com" + url.pathname +
        "#Intent;scheme=https;package=com.instagram.android;S.browser_fallback_url=" +
        encodeURIComponent(url.href) + ";end";
      event.preventDefault();
      try { window.location.assign(intent); } catch (_) { window.location.assign(url.href); }
      return;
    }
    // Use o link HTTPS nativo do Instagram na aba atual; iOS e WebViews
    // decidem se podem entregar o link ao app. Não use redirecionamento temporizado.
    if (a.target === "_blank") {
      a.target = "_self";
      setTimeout(() => { if (a.target === "_self") a.target = "_blank"; }, 0);
    }
  });
})();

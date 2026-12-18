(() => {
  'use strict';
  const standalone = window.matchMedia('(display-mode: standalone)');
  let offer = null;
  let installed = false;

  function update() {
    const openedAsApp = standalone.matches || navigator.standalone === true || installed;
    document.querySelectorAll('[data-cn-install-site]').forEach(link => { link.hidden = openedAsApp; });
    const button = document.querySelector('[data-cn-install-native]');
    if (button) button.hidden = !offer || openedAsApp;
    const status = document.querySelector('[data-cn-install-installed]');
    if (status) status.hidden = !openedAsApp;
  }

  window.addEventListener('beforeinstallprompt', event => {
    event.preventDefault();
    offer = event;
    update();
  });
  window.addEventListener('appinstalled', () => {
    offer = null;
    installed = true;
    update();
  });
  standalone.addEventListener?.('change', update);

  document.addEventListener('click', async event => {
    const link = event.target.closest?.('[data-cn-install-site], [data-cn-install-native]');
    if (!link || !offer || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const prompt = offer;
    offer = null;
    try {
      await prompt.prompt();
      const choice = await prompt.userChoice;
      if (choice.outcome === 'accepted') installed = true;
    } catch {
      window.location.assign('/instalar/');
    } finally {
      update();
    }
  });

  document.addEventListener('cn:nav-ready', update);
  update();
  if (window.isSecureContext && 'serviceWorker' in navigator) {
    navigator.serviceWorker.register('/sw.js', {scope: '/'}).catch(() => {});
  }
})();

(() => {
  'use strict';
  const status = document.querySelector('#aviso-status');
  const button = document.querySelector('#ativar-avisos');
  const install = document.querySelector('#instrucoes-ios');
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  const appleMobile = /iPad|iPhone|iPod/.test(navigator.userAgent) ||
    (/Mac/.test(navigator.platform) && navigator.maxTouchPoints > 1);

  if (appleMobile && !standalone) {
    status.textContent = 'No iPhone ou iPad, instale o app na Tela de Início e abra-o por lá para ativar os avisos.';
    install.hidden = false;
    return;
  }
  if (!isSecureContext || !('Notification' in window) || !('serviceWorker' in navigator) ||
      !('PushManager' in window)) {
    status.textContent = 'Este navegador não oferece notificações. Tente abrir o portal no Chrome ou no Safari compatível.';
    return;
  }

  const unavailable = 'Os avisos ainda não estão disponíveis. Você pode continuar lendo as notícias normalmente.';
  (async () => {
    const response = await fetch('/avisos/config.json', {cache: 'no-store'});
    if (!response.ok) throw Error();
    const {appId} = await response.json();
    if (!/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(appId)) {
      status.textContent = unavailable;
      return;
    }
    window.OneSignalDeferred = window.OneSignalDeferred || [];
    const sdk = document.createElement('script');
    sdk.src = 'https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js';
    sdk.onerror = () => { status.textContent = unavailable; };
    window.OneSignalDeferred.push(async OneSignal => {
      try {
        await OneSignal.init({
          appId,
          serviceWorkerPath: '/push/onesignal/OneSignalSDKWorker.js',
          serviceWorkerParam: {scope: '/push/onesignal/'},
          autoResubscribe: false,
          notifyButton: {enable: false},
          welcomeNotification: {disable: true},
          promptOptions: {slidedown: {prompts: [{type: 'push', autoPrompt: false}]}}
        });
        if (!OneSignal.Notifications.isPushSupported()) {
          status.textContent = 'Este navegador não oferece notificações.';
          return;
        }
        const subscription = OneSignal.User.PushSubscription;
        function render() {
          const active = subscription.optedIn && Boolean(subscription.token);
          const denied = Notification.permission === 'denied';
          button.hidden = denied && !active;
          button.textContent = active ? 'Desativar notificações' : 'Ativar notificações';
          status.textContent = active ? 'Notificações ativadas neste navegador.' : denied ?
            'As notificações estão bloqueadas. Para ativar, altere a permissão nas configurações do navegador.' :
            'As notificações estão desativadas neste navegador.';
        }
        subscription.addEventListener('change', render);
        OneSignal.Notifications.addEventListener('permissionChange', render);
        button.addEventListener('click', async () => {
          button.disabled = true;
          try {
            if (subscription.optedIn && subscription.token) await subscription.optOut();
            else await subscription.optIn();
            render();
          } catch {
            render();
            if (Notification.permission !== 'denied') status.textContent = 'Não consegui alterar os avisos. Tente novamente.';
          } finally {
            button.disabled = false;
          }
        });
        render();
      } catch {
        status.textContent = unavailable;
      }
    });
    document.head.append(sdk);
  })().catch(() => { status.textContent = unavailable; });
})();

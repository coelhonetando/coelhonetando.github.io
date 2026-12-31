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
        let busy = false;
        const isActive = () => Notification.permission === 'granted' &&
          Boolean(subscription.optedIn && subscription.token && subscription.id);
        function render() {
          if (busy) return;
          const active = isActive();
          const denied = Notification.permission === 'denied';
          button.hidden = denied && !active;
          button.textContent = active ? 'Desativar notificações' : 'Ativar notificações';
          status.textContent = active ? 'Notificações ativadas neste navegador.' : denied ?
            'As notificações estão bloqueadas. Abra as configurações do Chrome ou do navegador, permita as notificações deste site e volte aqui.' :
            'As notificações estão desativadas neste navegador.';
        }
        function waitForState(predicate, milliseconds = 12000) {
          return new Promise(resolve => {
            const deadline = Date.now() + milliseconds;
            function check() {
              if (predicate()) return resolve(true);
              if (Date.now() >= deadline) return resolve(false);
              setTimeout(check, 250);
            }
            check();
          });
        }
        async function withTimeout(operation, milliseconds = 30000) {
          let timer;
          try {
            return await Promise.race([
              operation(),
              new Promise((_, reject) => {
                timer = setTimeout(() => reject(new Error('Tempo excedido')), milliseconds);
              })
            ]);
          } finally {
            clearTimeout(timer);
          }
        }
        subscription.addEventListener('change', render);
        OneSignal.Notifications.addEventListener('permissionChange', render);
        button.addEventListener('click', async () => {
          if (busy) return;
          const disabling = isActive();
          busy = true;
          button.disabled = true;
          button.setAttribute('aria-busy', 'true');
          button.textContent = disabling ? 'Desativando notificações…' : 'Ativando notificações…';
          status.textContent = disabling ? 'Desativando os avisos…' :
            'Aguarde. Se o navegador pedir permissão, toque em Permitir.';
          let notice = '';
          try {
            if (disabling) {
              await withTimeout(() => subscription.optOut());
              if (!await waitForState(() => !subscription.optedIn)) {
                notice = 'Não consegui confirmar a desativação. Tente novamente.';
              }
            } else {
              if (Notification.permission === 'default') {
                // Solicitar a permissão diretamente durante o clique do visitante.
                await withTimeout(() => OneSignal.Notifications.requestPermission());
              }
              if (Notification.permission === 'granted') {
                if (!isActive()) await withTimeout(() => subscription.optIn());
                if (!await waitForState(isActive)) {
                  notice = 'A permissão foi concedida, mas a ativação ainda não foi concluída. Tente novamente no Chrome.';
                }
              } else if (Notification.permission !== 'denied') {
                notice = 'A permissão não foi concedida. Toque novamente em ativar e escolha Permitir.';
              }
            }
          } catch {
            if (Notification.permission !== 'denied') {
              notice = disabling ? 'Não consegui desativar os avisos. Tente novamente.' :
                'Não consegui concluir a ativação. Abra o site no Chrome, confira a permissão e tente novamente.';
            }
          } finally {
            busy = false;
            button.disabled = false;
            button.removeAttribute('aria-busy');
            render();
            if (notice && Notification.permission !== 'denied' && (disabling ? subscription.optedIn : !isActive())) {
              status.textContent = notice;
            }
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

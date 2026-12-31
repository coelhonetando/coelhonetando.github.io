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
        const WAIT_MS = 8000;
        let current = null;
        let notice = '';
        const isActive = () => Notification.permission === 'granted' &&
          Boolean(subscription.optedIn && subscription.token && subscription.id);
        function render() {
          if (current) return;
          const active = isActive();
          const denied = Notification.permission === 'denied';
          if (active || denied) notice = '';
          button.hidden = denied && !active;
          button.textContent = active ? 'Desativar notificações' : 'Ativar notificações';
          status.textContent = active ? 'Notificações ativadas neste navegador.' : denied ?
            'As notificações estão bloqueadas. Nas configurações do navegador, permita os avisos deste site e volte aqui.' :
            notice || 'As notificações estão desativadas neste navegador.';
        }
        function finish(attempt, message = '') {
          if (current !== attempt) return;
          clearInterval(attempt.poll);
          clearTimeout(attempt.timer);
          current = null;
          notice = message;
          button.disabled = false;
          button.removeAttribute('aria-busy');
          render();
        }
        function run(attempt, callback, onResolved) {
          try {
            // O SDK pode demorar para resolver a promessa, mesmo após mudar o estado.
            Promise.resolve(callback()).then(value => {
              if (current === attempt) {
                if (onResolved) onResolved(value);
                check();
              } else if (isActive() || Notification.permission === 'denied') {
                render();
              }
            }, () => {
              if (current === attempt) finish(attempt, failureMessage(attempt));
            });
          } catch {
            finish(attempt, failureMessage(attempt));
          }
        }
        function failureMessage(attempt) {
          if (attempt.disabling) return 'Não consegui confirmar a desativação. Tente novamente.';
          if (Notification.permission !== 'granted') return 'O navegador não liberou a permissão. Abra o site no Chrome e permita as notificações nas configurações.';
          if (!subscription.token) return 'A permissão foi liberada, mas o navegador ainda não criou a inscrição. Confira se as notificações do Chrome estão permitidas no celular e tente novamente.';
          if (!subscription.id || !subscription.optedIn) return 'A permissão foi liberada, mas a inscrição ainda não foi confirmada. Tente novamente.';
          return 'Não consegui confirmar a ativação. Tente novamente.';
        }
        function check() {
          const attempt = current;
          if (!attempt) { render(); return; }
          if (attempt.disabling) {
            if (!subscription.optedIn) finish(attempt);
            return;
          }
          const permission = Notification.permission;
          if (permission === 'denied') { finish(attempt); return; }
          if (isActive()) { finish(attempt); return; }
          if (permission === 'granted' && !attempt.startedOptIn) {
            attempt.startedOptIn = true;
            status.textContent = 'Permissão liberada. Confirmando sua inscrição…';
            run(attempt, () => subscription.optIn());
          }
        }
        subscription.addEventListener('change', check);
        OneSignal.Notifications.addEventListener('permissionChange', check);
        button.addEventListener('click', () => {
          if (current) return;
          const attempt = {disabling: isActive(), startedOptIn: false};
          current = attempt;
          notice = '';
          button.disabled = true;
          button.setAttribute('aria-busy', 'true');
          button.textContent = attempt.disabling ? 'Desativando notificações…' : 'Ativando notificações…';
          status.textContent = attempt.disabling ? 'Desativando os avisos…' :
            'Se o navegador pedir permissão, toque em Permitir.';
          attempt.poll = setInterval(check, 150);
          attempt.timer = setTimeout(() => {
            if (current !== attempt) return;
            check();
            if (current === attempt) finish(attempt, failureMessage(attempt));
          }, WAIT_MS);
          if (attempt.disabling) {
            run(attempt, () => subscription.optOut());
          } else if (Notification.permission === 'default') {
            // Acione a permissão nativa no gesto do usuário, sem esperar o SDK.
            run(attempt, () => Notification.requestPermission(), value => {
              if (value === 'default' && Notification.permission === 'default') {
                finish(attempt, 'A permissão não foi concedida. Toque novamente e escolha Permitir.');
              }
            });
          } else {
            check();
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

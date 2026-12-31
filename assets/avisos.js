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

  const repairKey = 'cn-push-repair-once';
  const workerPath = '/push/onesignal/OneSignalSDKWorker.js';
  const workerScope = '/push/onesignal/';
  let resumeRepair = false;
  try {
    const requested = Number(sessionStorage.getItem(repairKey) || 0);
    sessionStorage.removeItem(repairKey);
    resumeRepair = Notification.permission === 'granted' && requested > 0 && Date.now() - requested < 120000;
  } catch { /* Sem armazenamento, a recuperação continua manual. */ }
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
          serviceWorkerPath: workerPath,
          serviceWorkerParam: {scope: workerScope},
          // Só restaura automaticamente após o visitante pedir explicitamente a reconexão.
          autoResubscribe: resumeRepair,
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
        let repairFailed = false;
        const isActive = () => Notification.permission === 'granted' &&
          Boolean(subscription.optedIn && subscription.token && subscription.id);
        function render() {
          if (current) return;
          const active = isActive();
          const denied = Notification.permission === 'denied';
          if (active || denied) notice = '';
          button.hidden = denied && !active;
          const reconnect = !active && Notification.permission === 'granted' && !subscription.token;
          button.textContent = active ? 'Desativar notificações' : reconnect ? 'Reconectar notificações' : 'Ativar notificações';
          status.textContent = active ? 'Notificações ativadas neste navegador.' : denied ?
            'As notificações estão bloqueadas. Nas configurações do navegador, permita os avisos deste site e volte aqui.' :
            notice || (reconnect ? 'A permissão já está liberada. Reconecte sua inscrição para voltar a receber os avisos.' : 'As notificações estão desativadas neste navegador.');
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
          if (!subscription.token) return repairFailed ? 'Ainda não foi possível criar a inscrição. No Android, confira Configurações > Apps > Chrome > Notificações. Se estiver permitido, experimente outra rede.' : 'A permissão foi liberada, mas a inscrição não está pronta. Toque em Reconectar notificações para tentar recuperá-la.';
          if (!subscription.id || !subscription.optedIn) return 'A permissão foi liberada, mas a inscrição ainda não foi confirmada. Tente novamente.';
          return 'Não consegui confirmar a ativação. Tente novamente.';
        }
        function check() {
          const attempt = current;
          if (!attempt) { render(); return; }
          if (attempt.repairing) return;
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
        // Recupera só o registro de push deste site. Não toca em cookies,
        // armazenamento de sessão de outros recursos nem no worker principal do PWA.
        async function repair() {
          if (current || isActive() || Notification.permission !== 'granted') return;
          const attempt = {disabling: false, repairing: true};
          current = attempt;
          button.disabled = true;
          button.setAttribute('aria-busy', 'true');
          button.textContent = 'Reconectando notificações…';
          status.textContent = 'Restaurando sua inscrição de avisos…';
          const deadline = Date.now() + WAIT_MS;
          async function bounded(action) {
            let timer;
            try {
              return await Promise.race([action(), new Promise((_, reject) => {
                timer = setTimeout(() => reject(new Error('Tempo excedido')), Math.max(1, deadline - Date.now()));
              })]);
            } finally { clearTimeout(timer); }
          }
          try {
            const exactScope = new URL(workerScope, location.origin).href;
            const exactScript = new URL(workerPath, location.origin).href;
            let reg = await bounded(() => navigator.serviceWorker.getRegistration(exactScope));
            if (reg && reg.scope === exactScope && reg.active && reg.active.scriptURL === exactScript) {
              const existing = await bounded(() => reg.pushManager.getSubscription());
              // Só substitui a inscrição nativa obsoleta quando o SDK não tem token.
              if (existing && !subscription.token) {
                const removed = await bounded(() => existing.unsubscribe());
                if (!removed) throw new Error('Não foi possível renovar a inscrição');
              }
              // O SDK revalidará o registro na próxima inicialização.
            } else {
              // Não atualize ou remova a inscrição do worker raiz.
              await bounded(() => navigator.serviceWorker.register(workerPath, {scope: workerScope}));
            }
            sessionStorage.setItem(repairKey, String(Date.now()));
            location.reload();
          } catch {
            repairFailed = true;
            finish(attempt, 'Não consegui reconectar agora. Confira as notificações do Chrome nas configurações do celular ou tente outra rede.');
          }
        }
        function activate(force = false) {
          if (current) return;
          if (!force && Notification.permission === 'granted' && !subscription.token) { repair(); return; }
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
        }
        button.addEventListener('click', () => activate());
        render();
        if (resumeRepair && !isActive() && Notification.permission === 'granted') {
          repairFailed = true;
          activate(true);
        }
      } catch {
        status.textContent = unavailable;
      }
    });
    document.head.append(sdk);
  })().catch(() => { status.textContent = unavailable; });
})();

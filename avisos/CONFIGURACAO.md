# Avisos de novas publicações
1. No OneSignal, crie um app **Web Push → Custom Code** para https://coelhonetando.com.br, sem prompts automáticos nem mensagem de boas-vindas. Use o worker /push/onesignal/OneSignalSDKWorker.js, com escopo /push/onesignal/. Assim o worker atual do PWA fica separado.
2. Preencha o **App ID público** em avisos/config.json. Nunca coloque a chave de API no site, na documentação ou no código.
3. No GitHub, em Settings → Secrets and variables → Actions → Secrets, crie ONESIGNAL_APP_API_KEY com a App API Key do OneSignal. A chave é utilizada só no envio pelo GitHub Actions.
4. Abra /avisos/ no Android e faça um teste no próprio aparelho pelo painel do OneSignal, usando apenas a inscrição de teste. No iPhone, instale o app na Tela de Início e abra por lá. Teste também desativar os avisos. Não envie testes a todos.
5. Após o teste, configure a variável de repositório CN_PUSH_START_AT com a data/hora da ativação em UTC (ISO 8601, por exemplo AAAA-MM-DDTHH:MM:SSZ). Sem esta variável, o fluxo não envia. Não use uma data retroativa.
6. O fluxo consulta o feed publicado a cada meia hora (o GitHub pode atrasar), só considera posts das últimas 24 horas posteriores à ativação, verifica se a página individual responde e usa a mesma chave de idempotência por post em todo retry. Não publica no Instagram nem cria notícias. Remova a variável para pausar os envios.

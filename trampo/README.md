# Trampo em Coelho Neto

A página mantém a navegação oficial. Notícias tem um atalho para o mural; enquetes e importadores não são alterados. A URL pública em config.js aponta para o projeto Free em São Paulo; nenhuma credencial vai para o navegador.

## Antes de abrir o mural
1. Usar projeto Supabase dedicado à Redação e habilitar a extensão Cron. Aplicar a migração e publicar a Edge Function mural-trampo. Não colocar nenhuma chave administrativa no GitHub ou no site.
2. Validar os limites de cadastro da função em homologação e observar abuso (CORS sozinho não é autenticação nem barreira contra robôs). Não reutilizar a configuração do Turnstile reservada às enquetes.
3. Atualizar o aviso de privacidade com finalidade, responsável, contato, período de retenção, publicação opcional mediante o ato de enviar, provedores e canal de retirada. Só então preencher trampo/config.js com a URL pública da Edge Function e adicionar um link para /trampo/ em Notícias, preservando a navegação existente.
4. Em homologação, enviar com perfil fictício controlado: visitante não lista o pendente nem acessa a tabela diretamente; após aprovação vê apenas função e perfil; teste retirada e anúncio vencido, duplicatas, rejeição de entradas inválidas e remoção programada.

## Redação
Use o painel autenticado do projeto, com acesso restrito. Não exporte cadastro ao GitHub. Antes de aprovar, confirme pelo perfil informado que a própria pessoa enviou o anúncio e revise a função para evitar publicar outros dados pessoais. Altere somente o status para approved na linha correspondente, ainda não vencida. Para retirar, exclua a linha. O mural deixa de mostrar anúncios vencidos imediatamente e a tarefa horária elimina os registros vencidos. O prazo começa no envio.

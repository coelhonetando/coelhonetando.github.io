# Busca de notícias sob demanda

Utilitário da Redação do Coelhonetando. Python 3.9+, biblioteca padrão, sem conta, chave ou API paga. Inspirado no [backend RSS do projeto aberto GNews](https://gnews.readthedocs.io/en/latest/backends/rss.html); não depende do pacote nem copia seu código.

```sh
python3 scripts/buscar_noticias.py
python3 scripts/buscar_noticias.py --escopo coelho-neto --horas 1 --json
python3 scripts/buscar_noticias.py --escopo maranhao --horas 24 --termo "chuvas"
python3 scripts/buscar_noticias.py --escopo brasil --horas 24
python3 scripts/buscar_noticias.py --escopo mundo --horas 24
python3 -m unittest discover -s scripts -p test_buscar_noticias.py -v
```

O modo padrão agrupa nesta ordem: **Coelho Neto, Maranhão, Brasil, mundo**. A busca em Coelho Neto combina consultas gerais e por domínio. O script também entrega links das fontes locais para revisão manual: Portal da Cidade Coelho Neto, Coelho Neto 360 e Diário Oficial. Ele não lê diretamente essas páginas, e o Google Notícias pode não indexar uma publicação local. Se um feed falhar, há um link de busca para abrir no navegador. Se todos falharem, a execução sai com código 2, sem confundir falha com ausência de notícia.

A janela usa o horário da **publicação** no feed, não o momento do fato. Os links podem passar pelo agregador. Abra a reportagem original, confirme fato, data e local, procure confirmação oficial quando houver e explique em uma frase por que a pauta importa para quem mora em Coelho Neto. Para pauta de fora, só sugira se houver efeito local verificável ou interesse amplo claro. Exclua política e religião da seleção editorial. Não use “urgente” apenas porque o artigo é recente. Se a pauta depender de vídeo ou foto, confirme o registro e seu uso separadamente. Não publica, não roda agendado e não modifica o site.

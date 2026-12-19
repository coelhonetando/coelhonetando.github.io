begin;
set local lock_timeout = '5s';

-- A API pública continua mostrando apenas anúncios aprovados e não vencidos.
-- O prazo de 30 dias a partir do envio e a limpeza automática não mudam.
alter table public.trampo_anuncios
  drop constraint trampo_anuncios_status_check,
  add constraint trampo_anuncios_status_check
    check (status in ('pending', 'approved', 'inactive'));

commit;

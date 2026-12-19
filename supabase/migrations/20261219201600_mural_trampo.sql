begin;
create extension if not exists pg_cron;

create table public.trampo_anuncios (
  id uuid primary key default gen_random_uuid(),
  role text not null check (char_length(role) between 3 and 100),
  instagram text not null check (instagram ~ '^[a-z0-9_][a-z0-9_.]{0,29}$' and instagram !~ '\.\.|[.]$'),
  notice text not null check (notice = 'mural-v1'),
  status text not null default 'pending' check (status in ('pending', 'approved')),
  submitted_at timestamptz not null default now(),
  expires_at timestamptz not null default (now() + interval '30 days'),
  constraint trampo_one_per_profile unique (instagram)
);
alter table public.trampo_anuncios enable row level security;
revoke all on table public.trampo_anuncios from public, anon, authenticated, service_role;
grant select on table public.trampo_anuncios to service_role;
create index trampo_expiry_idx on public.trampo_anuncios(expires_at);
create function public.trampo_enviar(p_role text, p_instagram text, p_notice text)
returns integer
language plpgsql security definer set search_path = ''
as $
begin
  perform pg_catalog.pg_advisory_xact_lock(529756213);
  if exists (select 1 from public.trampo_anuncios where instagram = p_instagram and expires_at > now()) then
    return 409;
  end if;
  if (select count(*) from public.trampo_anuncios where submitted_at >= now() - interval '10 min') >= 12
     or (select count(*) from public.trampo_anuncios where submitted_at >= now() - interval '24 hours') >= 80 then
    return 429;
  end if;
  delete from public.trampo_anuncios where instagram = p_instagram and expires_at <= now();
  insert into public.trampo_anuncios(role,instagram,notice) values(p_role,p_instagram,p_notice);
  return 201;
end;
$;
revoke execute on function public.trampo_enviar(text,text,text) from public, anon, authenticated;
grant execute on function public.trampo_enviar(text,text,text) to service_role;
select cron.schedule('limpar-trampo-expirados', '17 * * * *', $$
  delete from public.trampo_anuncios where expires_at <= now();
$$);
commit;

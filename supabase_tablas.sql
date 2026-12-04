-- =====================================================================
-- TautiAstra · Tablas para Supabase (PostgreSQL)
-- Cómo usarlo: Supabase → tu proyecto → SQL Editor → New query →
-- pega TODO este archivo → Run. Se puede correr varias veces sin problema.
-- =====================================================================

-- 1) Cada vez que alguien calcula su carta (y aceptó guardar sus datos)
create table if not exists public.cartas_calculadas (
    id                 bigint generated always as identity primary key,
    creado_en          timestamptz not null default now(),
    nombre             text,
    fecha_nacimiento   date not null,
    hora_nacimiento    time not null,
    lugar              text,
    pais               text,
    lat                double precision,
    lng                double precision,
    zona_horaria       text,
    signo_sol          text,
    signo_luna         text,
    signo_ascendente   text,
    elemento_dominante text
);

-- 2) Personas suscritas al horóscopo diario
create table if not exists public.suscriptores (
    correo             text primary key,
    nombre             text,
    fecha_nacimiento   date not null,
    hora_nacimiento    time not null,
    lugar              text,
    pais               text,
    lat                double precision not null,
    lng                double precision not null,
    zona_horaria       text not null,
    signo_sol          text,
    signo_luna         text,
    signo_ascendente   text,
    activo             boolean not null default true,
    consentimiento_en  timestamptz not null default now(),
    creado_en          timestamptz not null default now(),
    actualizado_en     timestamptz not null default now(),
    ultimo_envio       date
);

-- 3) Historial de canciones enviadas (para no repetirle canciones a nadie)
create table if not exists public.canciones_enviadas (
    id        bigint generated always as identity primary key,
    correo    text not null references public.suscriptores(correo) on delete cascade,
    fecha     date not null default current_date,
    artista   text not null,
    titulo    text not null
);
create index if not exists canciones_enviadas_correo_idx on public.canciones_enviadas (correo);

-- Seguridad: activamos RLS SIN políticas públicas. Así nadie puede leer los
-- datos con la llave pública de Supabase; solo tu app, que entra con la
-- cadena de conexión de Postgres (usuario dueño de las tablas).
alter table public.cartas_calculadas  enable row level security;
alter table public.suscriptores       enable row level security;
alter table public.canciones_enviadas enable row level security;

-- =====================================================================
-- Vistas listas para análisis (ábrelas en Table Editor o consúltalas)
-- =====================================================================
create or replace view public.v_cartas_por_signo_sol as
select signo_sol, count(*) as cartas
from public.cartas_calculadas group by signo_sol order by cartas desc;

create or replace view public.v_cartas_por_dia as
select (creado_en at time zone 'America/Bogota')::date as dia, count(*) as cartas
from public.cartas_calculadas group by 1 order by 1;

create or replace view public.v_suscriptores_activos as
select correo, nombre, signo_sol, signo_luna, signo_ascendente, lugar, creado_en, ultimo_envio
from public.suscriptores where activo;

-- Las vistas respetan los permisos de quien consulta (no exponen datos por la API pública)
alter view public.v_cartas_por_signo_sol  set (security_invoker = true);
alter view public.v_cartas_por_dia        set (security_invoker = true);
alter view public.v_suscriptores_activos  set (security_invoker = true);

-- SUPERCP: таблица студентов с уникальными ключами доступа
-- Выполните в Supabase → SQL Editor

create table if not exists public.students (
  id uuid primary key default gen_random_uuid(),
  login text not null unique,
  password text not null,
  access_key text not null unique,
  role text not null default 'user' check (role in ('user', 'admin')),
  fio text,
  active boolean not null default true,
  created_at timestamptz not null default now(),
  unique (login, role)
);

-- RLS: для service_role key RLS не мешает; для anon включите политики отдельно
alter table public.students enable row level security;

-- Пример: студент-пользователь
insert into public.students (login, password, access_key, role, fio)
values (
  'student',
  'lab123',
  'scp-' || encode(gen_random_bytes(8), 'hex'),
  'user',
  'Батулин И.И.'
) on conflict (login, role) do nothing;

-- Пример: администратор (другой логин и ключ!)
insert into public.students (login, password, access_key, role, fio)
values (
  'admin',
  'AdminSecure-2026',
  'scp-admin-' || encode(gen_random_bytes(6), 'hex'),
  'admin',
  'Администратор кластера'
) on conflict (login, role) do nothing;

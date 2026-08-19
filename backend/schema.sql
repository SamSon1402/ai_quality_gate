create extension if not exists pgcrypto;

create table if not exists evaluation_datasets (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  version text not null,
  payload jsonb not null,
  created_at timestamptz not null default now(),
  unique(name, version)
);

create table if not exists evaluation_runs (
  id uuid primary key,
  dataset_name text not null,
  dataset_version text not null,
  baseline_version text not null,
  candidate_version text not null,
  status text not null,
  payload jsonb not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists evaluation_runs_status_idx
on evaluation_runs(status);

create index if not exists evaluation_runs_candidate_idx
on evaluation_runs(candidate_version);

-- Production next step:
-- store case-level traces separately for efficient querying,
-- add organization_id, RLS, retention policies and immutable audit logs.

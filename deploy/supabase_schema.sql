-- Run this in your Supabase SQL Editor (https://supabase.com/dashboard/project/izjzrseltdyadprvuqvg/sql/new)
CREATE TABLE IF NOT EXISTS users (
  user_id BIGSERIAL PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS predictions (
  prediction_id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
  input_text TEXT,
  symptoms_json TEXT NOT NULL,
  top_disease TEXT NOT NULL,
  confidence DOUBLE PRECISION NOT NULL,
  triage_level TEXT NOT NULL,
  result_json TEXT NOT NULL,
  model_version TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_pred_user_time ON predictions(user_id, created_at DESC);

CREATE TABLE IF NOT EXISTS model_registry (
  version TEXT PRIMARY KEY,
  algorithm TEXT NOT NULL,
  cv_accuracy DOUBLE PRECISION,
  metrics_json TEXT,
  is_active INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_log (
  log_id BIGSERIAL PRIMARY KEY,
  user_id BIGINT,
  action TEXT NOT NULL,
  detail TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

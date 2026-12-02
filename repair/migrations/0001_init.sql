-- Scopit Repair: Cloudflare D1 schema.
-- Apply with: npm run db:migrate:local  (or db:migrate:remote)

-- Contractor listings. A row starts as 'pending' when a contractor joins.
-- Only an admin can approve it, and it is public only while it is approved,
-- has a slug, and the email address has been confirmed.
CREATE TABLE contractors (
  id                   TEXT PRIMARY KEY,
  slug                 TEXT UNIQUE,
  status               TEXT NOT NULL DEFAULT 'pending'
                         CHECK (status IN ('pending', 'approved', 'rejected', 'removed')),
  business_name        TEXT NOT NULL,
  contact_name         TEXT NOT NULL,
  email                TEXT NOT NULL UNIQUE,         -- sign-in and where messages go; never shown publicly
  email_verified_at    TEXT,
  phone                TEXT NOT NULL,                -- shown publicly only when show_phone = 1
  show_phone           INTEGER NOT NULL DEFAULT 0,
  website              TEXT,
  base_city            TEXT NOT NULL,
  base_state           TEXT NOT NULL,
  service_areas        TEXT NOT NULL DEFAULT '[]',   -- JSON array of "City, ST"
  trades               TEXT NOT NULL DEFAULT '[]',   -- JSON array of service codes (src/shared/services.ts)
  description          TEXT NOT NULL,
  license_number       TEXT,                         -- as entered by the contractor
  license_state        TEXT,
  license_verified_on  TEXT,                         -- YYYY-MM-DD, set by an admin after checking the state lookup
  accepts_insurance    INTEGER NOT NULL DEFAULT 0,   -- works on insurance claim jobs
  terms_version        TEXT NOT NULL,
  agreements           TEXT NOT NULL,                -- JSON: which statements were ticked
  agreed_at            TEXT NOT NULL,
  created_at           TEXT NOT NULL,
  updated_at           TEXT NOT NULL,
  approved_on          TEXT,                         -- YYYY-MM-DD the listing first went live
  reviewed_at          TEXT,
  admin_note           TEXT,                         -- internal only
  ip_hash              TEXT
);
CREATE INDEX idx_contractors_status ON contractors (status);

-- Portfolio projects. 'draft' and 'published' are set by the contractor;
-- 'hidden' only by an admin.
CREATE TABLE projects (
  id                   TEXT PRIMARY KEY,             -- short, URL-safe
  contractor_id        TEXT NOT NULL REFERENCES contractors (id) ON DELETE CASCADE,
  status               TEXT NOT NULL DEFAULT 'draft'
                         CHECK (status IN ('draft', 'published', 'hidden')),
  title                TEXT NOT NULL,
  service              TEXT NOT NULL,
  city                 TEXT NOT NULL,
  state                TEXT NOT NULL,
  property_type        TEXT NOT NULL,
  payment_type         TEXT NOT NULL CHECK (payment_type IN ('cash', 'insurance')),
  cost_low             INTEGER,                      -- cash jobs: approximate total, whole dollars
  cost_high            INTEGER,                      -- cash jobs: top of a range, optional
  deductible           INTEGER,                      -- insurance jobs: the owner's deductible
  description          TEXT NOT NULL,
  completed_on         TEXT,                         -- YYYY-MM
  created_at           TEXT NOT NULL,
  updated_at           TEXT NOT NULL,
  published_at         TEXT,
  hidden_reason        TEXT                          -- internal: why an admin hid it
);
CREATE INDEX idx_projects_contractor ON projects (contractor_id, status);
CREATE INDEX idx_projects_published ON projects (status, published_at);

-- Photos live in R2 (binding MEDIA); these rows point to them.
CREATE TABLE project_photos (
  id                   TEXT PRIMARY KEY,
  project_id           TEXT NOT NULL REFERENCES projects (id) ON DELETE CASCADE,
  key                  TEXT NOT NULL,                -- full size, served at /media/<key>
  thumb_key            TEXT NOT NULL,
  width                INTEGER NOT NULL,
  height               INTEGER NOT NULL,
  caption              TEXT,
  position             INTEGER NOT NULL DEFAULT 0,
  created_at           TEXT NOT NULL
);
CREATE INDEX idx_photos_project ON project_photos (project_id, position);

-- One-time sign-in links. Only a hash of the token is stored.
CREATE TABLE login_tokens (
  token_hash           TEXT PRIMARY KEY,
  contractor_id        TEXT NOT NULL REFERENCES contractors (id) ON DELETE CASCADE,
  created_at           TEXT NOT NULL,
  expires_at           TEXT NOT NULL,
  used_at              TEXT
);

-- Signed-in sessions. Only a hash of the cookie value is stored.
CREATE TABLE sessions (
  id_hash              TEXT PRIMARY KEY,
  contractor_id        TEXT NOT NULL REFERENCES contractors (id) ON DELETE CASCADE,
  created_at           TEXT NOT NULL,
  expires_at           TEXT NOT NULL
);
CREATE INDEX idx_sessions_contractor ON sessions (contractor_id);

-- Messages from homeowners and building owners to one contractor. Photos
-- are attached to the email and not stored. Rows are deleted after the
-- retention period (INQUIRY_RETENTION_DAYS).
CREATE TABLE inquiries (
  id                   TEXT PRIMARY KEY,
  created_at           TEXT NOT NULL,
  contractor_id        TEXT NOT NULL,
  business_name        TEXT NOT NULL,
  name                 TEXT NOT NULL,
  email                TEXT,
  phone                TEXT,
  preferred_contact    TEXT NOT NULL,
  best_time            TEXT,
  location             TEXT,
  property_type        TEXT,
  pay_plan             TEXT,
  problems             TEXT NOT NULL DEFAULT '[]',   -- JSON array of service codes
  problem_other        TEXT,
  message              TEXT NOT NULL,
  photo_count          INTEGER NOT NULL DEFAULT 0,
  consent_text         TEXT NOT NULL,
  consent_at           TEXT NOT NULL,
  delivery_status      TEXT NOT NULL DEFAULT 'queued'
                         CHECK (delivery_status IN ('queued', 'sent', 'failed')),
  provider_message_id  TEXT,
  ip_hash              TEXT
);
CREATE INDEX idx_inquiries_created ON inquiries (created_at);
CREATE INDEX idx_inquiries_contractor ON inquiries (contractor_id, created_at);

-- Per-IP submission counts for simple rate limiting. IPs are stored only as
-- salted hashes. Rows older than a day are pruned automatically.
CREATE TABLE rate_events (
  bucket               TEXT NOT NULL,
  ip_hash              TEXT NOT NULL,
  created_at           TEXT NOT NULL
);
CREATE INDEX idx_rate_events ON rate_events (bucket, ip_hash, created_at);

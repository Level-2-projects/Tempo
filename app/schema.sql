CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS projects (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  name_ar TEXT NOT NULL DEFAULT '',              -- the Arabic name, when the project has one
  description_ar TEXT NOT NULL DEFAULT '',
  start_date TEXT NOT NULL,
  deadline TEXT,
  weekend TEXT NOT NULL DEFAULT 'fri,sat',
  owner_id INTEGER NOT NULL REFERENCES users(id),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Membership: the workload limit lives here (per project), not on the user.
CREATE TABLE IF NOT EXISTS members (
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id),
  role TEXT NOT NULL DEFAULT 'member',            -- 'manager' | 'member'
  workload_limit INTEGER NOT NULL DEFAULT 10 CHECK (workload_limit >= 1),
  job_title TEXT NOT NULL DEFAULT '',             -- what this person does on the project
  duties TEXT NOT NULL DEFAULT '',                -- what exactly they work on
  job_title_ar TEXT NOT NULL DEFAULT '',          -- the same two in Arabic, for the Arabic view
  duties_ar TEXT NOT NULL DEFAULT '', 
  backup_user_id INTEGER,                         -- who the manager chose to cover for them (optional)
  can_manage_tasks INTEGER NOT NULL DEFAULT 0,    -- access: add/edit/delete tasks and dependencies
  can_view_all INTEGER NOT NULL DEFAULT 1,        -- access: see Overview, Tasks, Board, Team, Schedule
  can_view_reports INTEGER NOT NULL DEFAULT 1,    -- access: see What-if and Report
  email_notifications INTEGER NOT NULL DEFAULT 1, -- the member can turn their own emails off
  PRIMARY KEY (project_id, user_id)
);

-- Skills per member. level is set by the manager (1 to 5); NULL means "not rated yet".
CREATE TABLE IF NOT EXISTS member_skills (
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id),
  skill TEXT NOT NULL,
  level INTEGER CHECK (level IS NULL OR level BETWEEN 1 AND 5),
  PRIMARY KEY (project_id, user_id, skill)
);

CREATE TABLE IF NOT EXISTS tasks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  title_ar TEXT NOT NULL DEFAULT '',              -- the Arabic title, when the task has one
  description_ar TEXT NOT NULL DEFAULT '',
  duration INTEGER NOT NULL CHECK (duration > 0),   -- expected days (the plan)
  optimistic INTEGER,                                -- best case (PERT)
  pessimistic INTEGER,                               -- worst case (PERT)
  priority TEXT NOT NULL DEFAULT 'Medium',
  status TEXT NOT NULL DEFAULT 'To Do',
  assignee_id INTEGER REFERENCES users(id),
  progress INTEGER NOT NULL DEFAULT 0 CHECK (progress BETWEEN 0 AND 100),
  actual_duration INTEGER,                           -- revised days once reality differs from plan
  skill TEXT NOT NULL DEFAULT '',                    -- skill the task needs (used to pick who takes late work)
  completed_at TEXT,                                 -- date the task was marked Completed
  due_override TEXT                                  -- new due date after a manager reassigns late work
);

CREATE TABLE IF NOT EXISTS dependencies (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  predecessor_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  successor_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  UNIQUE (predecessor_id, successor_id)
);

CREATE TABLE IF NOT EXISTS task_criteria (
  task_id INTEGER PRIMARY KEY REFERENCES tasks(id) ON DELETE CASCADE,
  criteria TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reviews (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  repo_url TEXT NOT NULL,
  result TEXT NOT NULL,                        -- JSON: items, summary, method
  estimate INTEGER NOT NULL,
  claimed INTEGER NOT NULL,                    -- member's own progress at submission
  state TEXT NOT NULL DEFAULT 'pending',       -- pending | approved | rejected
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Commitment points: a suggested +/- per task, applied only when the manager approves it.
CREATE TABLE IF NOT EXISTS score_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id),
  task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  kind TEXT NOT NULL,                                -- 'late' | 'ontime'
  points INTEGER NOT NULL,
  days_late INTEGER NOT NULL DEFAULT 0,
  reason TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'pending',            -- 'pending' | 'approved' | 'dismissed'
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (task_id, user_id, kind)
);

-- Salary deductions are only ever recorded by the manager, with the manager's own amount.
CREATE TABLE IF NOT EXISTS deductions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id),
  task_id INTEGER REFERENCES tasks(id) ON DELETE SET NULL,
  amount REAL NOT NULL CHECK (amount > 0),
  currency TEXT NOT NULL DEFAULT 'EGP',
  note TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'confirmed',          -- 'confirmed' | 'cancelled'
  created_by INTEGER NOT NULL REFERENCES users(id),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Every email Tempo wants to send, and what happened to it. dedupe_key stops repeats.
CREATE TABLE IF NOT EXISTS email_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
  user_id INTEGER REFERENCES users(id),
  to_email TEXT NOT NULL,
  kind TEXT NOT NULL,
  subject TEXT NOT NULL,
  body TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending',            -- 'pending' | 'sent' | 'failed' | 'not_configured' | 'skipped'
  error TEXT NOT NULL DEFAULT '',
  attempts INTEGER NOT NULL DEFAULT 0,
  dedupe_key TEXT UNIQUE,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  sent_at TEXT
);

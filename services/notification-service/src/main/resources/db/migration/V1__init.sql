-- Notification Service schema v1 (Postgres notification_db)

-- variable spending the user records ("market 1.200 TL"). The fixed monthly payments (rent, bills, installments)
-- are NOT recorded here: they come from the Finance profile and are counted on their due day
CREATE TABLE spending_entries (
    id          BIGSERIAL     PRIMARY KEY,
    user_id     VARCHAR(100)  NOT NULL,
    amount      NUMERIC(18,2) NOT NULL CONSTRAINT spending_entries_amount_check CHECK (amount > 0),
    category    VARCHAR(20)   NOT NULL CONSTRAINT spending_entries_category_check
                CHECK (category IN ('FOOD', 'SHOPPING', 'TRANSPORT', 'ENTERTAINMENT', 'HEALTH', 'EDUCATION', 'TRAVEL', 'OTHER')),
    note        VARCHAR(120),
    spent_on    DATE          NOT NULL,
    created_at  TIMESTAMPTZ   NOT NULL DEFAULT now()
);
-- "this month" and "last 30 days" of one user: an index seek on (user, date)
CREATE INDEX ix_spending_entries_user_spent_on ON spending_entries (user_id, spent_on DESC);

-- per-user settings; no row = defaults (limit from the profile's undated payments, reminders 3 days ahead)
CREATE TABLE budget_settings (
    user_id        VARCHAR(100)  PRIMARY KEY,
    monthly_limit  NUMERIC(18,2) CONSTRAINT budget_settings_monthly_limit_check CHECK (monthly_limit >= 0),
    reminder_days  INT           NOT NULL DEFAULT 3 CONSTRAINT budget_settings_reminder_days_check CHECK (reminder_days BETWEEN 0 AND 7),
    updated_at     TIMESTAMPTZ   NOT NULL DEFAULT now()
);

-- the inbox: each warning once. dedupe_key says what the warning is about ("PAYMENT_DUE:RENT:Kira:2026-12-09"),
-- so the daily job and every new spending can evaluate again without repeating a warning
CREATE TABLE notifications (
    id          BIGSERIAL     PRIMARY KEY,
    user_id     VARCHAR(100)  NOT NULL,
    type        VARCHAR(30)   NOT NULL,
    severity    VARCHAR(10)   NOT NULL CONSTRAINT notifications_severity_check CHECK (severity IN ('INFO', 'WARNING', 'CRITICAL')),
    title       VARCHAR(120)  NOT NULL,
    message     VARCHAR(1000) NOT NULL,
    event_date  DATE,
    dedupe_key  VARCHAR(200)  NOT NULL,
    -- the numbers behind the message, for the AI to explain without inventing any
    facts       JSONB         NOT NULL DEFAULT '{}'::jsonb,
    created_at  TIMESTAMPTZ   NOT NULL DEFAULT now(),
    read_at     TIMESTAMPTZ,
    CONSTRAINT uq_notifications_user_dedupe UNIQUE (user_id, dedupe_key)
);
-- the newest first, per user
CREATE INDEX ix_notifications_user_created ON notifications (user_id, created_at DESC);

-- every user the service has seen (any call); the daily job evaluates these users
CREATE TABLE watched_users (
    user_id        VARCHAR(100) PRIMARY KEY,
    first_seen_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

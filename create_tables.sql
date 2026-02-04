CREATE TABLE IF NOT EXISTS jobs (
    id UUID PRIMARY KEY,
    name TEXT NOT NULL,
    payload JSONB,
    status TEXT DEFAULT 'PENDING',
    priority INT DEFAULT 5,
    retries INT DEFAULT 0,
    max_retries INT DEFAULT 3,
    scheduled_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

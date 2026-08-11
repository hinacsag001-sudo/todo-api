-- Runs automatically the first time the Postgres container starts
-- (Postgres's official image executes every .sql file in
-- /docker-entrypoint-initdb.d/ against an empty data directory only).

CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    done BOOLEAN NOT NULL DEFAULT FALSE
);

INSERT INTO tasks (title, done)
SELECT * FROM (VALUES
    ('Buy milk', FALSE),
    ('Write README', FALSE),
    ('Learn SQL', FALSE)
) AS seed(title, done)
WHERE NOT EXISTS (SELECT 1 FROM tasks);

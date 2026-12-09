-- Part A: read-only examples against the real posts table.
SELECT * FROM posts;
SELECT * FROM posts WHERE published = TRUE AND id > 0;
SELECT * FROM posts WHERE id = 1 OR id = 2;
SELECT * FROM posts WHERE id IN (1, 2);
SELECT * FROM posts WHERE title LIKE '%FastAPI%';
SELECT * FROM posts ORDER BY created_at DESC, id DESC LIMIT 10 OFFSET 0;

-- Safe write demonstrations: use a temporary table, not your real posts.
-- Run the following block together in one session.
BEGIN;
CREATE TEMP TABLE recap_posts (LIKE public.posts INCLUDING ALL) ON COMMIT DROP;
INSERT INTO recap_posts (title, content)
VALUES ('SQL recap', 'Temporary example') RETURNING *;
UPDATE recap_posts SET published = FALSE WHERE title = 'SQL recap' RETURNING *;
DELETE FROM recap_posts WHERE title = 'SQL recap' RETURNING *;
ROLLBACK;

-- Part A: Open a NEW query tool connected to fastapi, then run this file.
SELECT current_database();

CREATE TABLE IF NOT EXISTS public.posts (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title VARCHAR NOT NULL,
    content VARCHAR NOT NULL,
    published BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Optional sample rows. Existing matching sample titles/content are skipped.
INSERT INTO public.posts (title, content)
SELECT seed.title, seed.content
FROM (VALUES
    ('Learning FastAPI', 'Today I started learning FastAPI'),
    ('Learning PostgreSQL', 'PostgreSQL is interesting')
) AS seed(title, content)
WHERE NOT EXISTS (
    SELECT 1 FROM public.posts AS p
    WHERE p.title = seed.title AND p.content = seed.content
)
RETURNING *;

SELECT * FROM public.posts ORDER BY id;

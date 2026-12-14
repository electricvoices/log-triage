-- 1. Noisiest in the last 24h
SELECT f.container,
    LEFT(f.pattern, 60) AS pattern,
    SUM(o.count) AS total
FROM fingerprints AS f
JOIN occurrences AS o ON f.print_id = o.print_id
WHERE o.hour > NOW() - INTERVAL '24h'
GROUP BY f.container, pattern
ORDER BY total DESC
LIMIT 5;

-- 2. Errors "first seen" in the last hour
SELECT container,
    LEFT(pattern, 60) AS pattern,
    first_seen
FROM fingerprints
WHERE first_seen > NOW() - INTERVAL '1h'
ORDER BY first_seen DESC;

-- 3. Hour-over-hour change per container
WITH hourly AS (
    SELECT f.container,
        o.hour,
        SUM(o.count) AS total
    FROM fingerprints AS f
    JOIN occurrences AS o ON f.print_id = o.print_id
    GROUP BY f.container, o.hour)
SELECT container, hour, total,
    LAG(total) OVER (PARTITION BY container ORDER BY hour) AS prev_hour,
    total - LAG(total) OVER (PARTITION BY container ORDER BY hour) AS change
FROM hourly
ORDER BY container, hour;

-- 4. Errors that happened yesterday but not today ("went quiet")
SELECT f.container,
    LEFT(f.pattern, 60) AS pattern,
    SUM(o.count) AS yesterday_total
FROM fingerprints AS f
JOIN occurrences AS o ON f.print_id = o.print_id
WHERE o.hour >= CURRENT_DATE - 1
    AND o.hour < CURRENT_DATE
    AND NOT EXISTS (
        SELECT 1 FROM occurrences AS t
        WHERE t.print_id = f.print_id
            AND t.hour >= CURRENT_DATE)
GROUP BY f.container, f.pattern;

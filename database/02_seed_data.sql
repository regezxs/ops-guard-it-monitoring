
SET search_path TO opsguard, public;

INSERT INTO monitored_services (
    name,
    url,
    check_interval
)
VALUES
    (
        'Google',
        'https://www.google.com',
        30
    ),
    (
        'GitHub API',
        'https://api.github.com',
        120
    ),
    (
        'JSONPlaceholder API',
        'https://jsonplaceholder.typicode.com/posts/1',
        30
    )
ON CONFLICT (name) DO NOTHING;

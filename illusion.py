# illusion.py
from canary import generate_canary_key
def generate_illusion(attack_type: str, path: str, attacker_ip: str = "unknown") -> tuple[str, int, str]:
    """
    Returns: (content_body, status_code, media_type)
    """

    # 1. Fake .env / Config File
    if attack_type == "SECRET_PROBE":
        aws_key = generate_canary_key(attacker_ip, path, "AWS_KEY")
        github_token = generate_canary_key(attacker_ip, path, "GITHUB_TOKEN")
        stripe_key = generate_canary_key(attacker_ip, path, "STRIPE_KEY")
        openai_key = generate_canary_key(attacker_ip, path, "OPENAI_KEY")
        jwt_secret = generate_canary_key(attacker_ip, path, "JWT_SECRET")

        fake_env = (
            "APP_ENV=production\n"
            "APP_DEBUG=false\n"
            "DB_CONNECTION=pgsql\n"
            "DB_HOST=127.0.0.1\n"
            "DB_PORT=5432\n"
            "DB_DATABASE=corporate_prod\n"
            "DB_USERNAME=admin\n"
            "DB_PASSWORD=P@ssw0rd2026!Secure\n"
            f"JWT_SECRET={jwt_secret}\n"
            f"AWS_ACCESS_KEY_ID={aws_key}\n"
            "AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY\n"
            f"GITHUB_TOKEN={github_token}\n"
            f"STRIPE_SECRET_KEY={stripe_key}\n"
            f"OPENAI_API_KEY={openai_key}\n"
        )
        return fake_env, 200, "text/plain"

    # 2. Fake Database Error
    elif attack_type == "SQL_INJECTION":
        fake_error = (
            "Internal Server Error: QueryFailedError: syntax error at or near \"UNION\"\n"
            "LINE 1: SELECT * FROM users WHERE id = '1' UNION SELECT username, password...\n"
            "                                           ^\n"
            "    at Connection.parseE (/app/node_modules/pg/lib/connection.js:614:11)\n"
            "    at Connection.parseMessage (/app/node_modules/pg/lib/connection.js:413:19)"
        )
        return fake_error, 500, "text/plain"

    # 3. Fake Linux /etc/passwd
    elif attack_type == "PATH_TRAVERSAL":
        fake_passwd = (
            "root:x:0:0:root:/root:/bin/bash\n"
            "daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin\n"
            "bin:x:2:2:bin:/bin:/usr/sbin/nologin\n"
            "www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin\n"
            "backup:x:34:34:backup:/var/backups:/usr/sbin/nologin\n"
            "axion_admin:x:1001:1001:Axion Service:/home/axion_admin:/bin/bash\n"
        )
        return fake_passwd, 200, "text/plain"

    # 4. Fallback Default
    default_html = "<html><body><h1>404 Not Found</h1></body></html>"
    return default_html, 404, "text/html"
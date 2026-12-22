"""Start-from-empty helper for running the tests against MySQL (TEMPO_MYSQL_TEST=1)."""

import os


def enabled():
    return bool(os.environ.get("TEMPO_MYSQL_TEST") and os.environ.get("TEMPO_MYSQL_HOST"))


def reset():
    """Drop the test database so every test starts empty. Refuses any name without "test" in it."""
    if not enabled():
        return
    name = os.environ.get("TEMPO_MYSQL_DB", "tempo")
    if "test" not in name.lower():
        raise SystemExit(
            f"Refusing to run tests on database '{name}': they erase it. "
            "Use a name that contains 'test', e.g. TEMPO_MYSQL_DB=tempo_test"
        )
    import pymysql

    con = pymysql.connect(
        host=os.environ["TEMPO_MYSQL_HOST"],
        port=int(os.environ.get("TEMPO_MYSQL_PORT", "3306")),
        user=os.environ.get("TEMPO_MYSQL_USER", "root"),
        password=os.environ.get("TEMPO_MYSQL_PASSWORD", ""),
    )
    with con.cursor() as c:
        c.execute(f"DROP DATABASE IF EXISTS `{name}`")
    con.commit()
    con.close()

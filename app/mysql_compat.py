"""Let the app's SQL (written for SQLite) run on MySQL / MariaDB."""

import os
import re
import sqlite3
from decimal import Decimal

import pymysql
from pymysql.constants import CLIENT, FIELD_TYPE
from pymysql.converters import conversions


class Row:
    """A result row that reads like ``sqlite3.Row``: by name, by position, or as a mapping.

    It is deliberately **not** a ``dict`` subclass. A dict iterates over its keys; a database row
    iterates over its values, so inheriting from dict would break the dict contract the moment
    somebody wrote ``for value in row``. This class keeps the row's own contract and offers
    ``keys()``, ``values()``, ``items()``, ``get()`` and ``dict(row)`` for the code that wants a
    mapping.
    """

    __slots__ = ("_names", "_values")

    def __init__(self, mapping):
        self._names = list(mapping.keys())
        self._values = list(mapping.values())

    def __getitem__(self, key):
        if isinstance(key, int):
            return self._values[key]
        return self._values[self._names.index(key)]

    def __iter__(self):
        return iter(self._values)

    def __len__(self):
        return len(self._values)

    def __contains__(self, key):
        return key in self._names

    def __repr__(self):
        return f"Row({dict(self.items())!r})"

    def keys(self):
        return list(self._names)

    def values(self):
        return list(self._values)

    def items(self):
        return list(zip(self._names, self._values, strict=False))

    def get(self, key, default=None):
        try:
            return self[key]
        except (KeyError, ValueError, IndexError):
            return default

    def as_dict(self):
        return dict(self.items())


class Result:
    def __init__(self, cur):
        self.lastrowid, self.rowcount = cur.lastrowid, cur.rowcount
        self.rows = [Row(r) for r in cur.fetchall()] if cur.description else []

    def fetchone(self):
        return self.rows.pop(0) if self.rows else None

    def fetchall(self):
        rows, self.rows = self.rows, []
        return rows

    def __iter__(self):
        return iter(self.fetchall())


def translate(sql, params):
    sql = sql.replace("INSERT OR IGNORE", "INSERT IGNORE").replace("INSERT OR REPLACE", "REPLACE")
    if not params:
        return sql
    sql = sql.replace("%", "%%")
    if isinstance(params, dict):
        return re.sub(r":([a-zA-Z_]\w*)", r"%(\1)s", sql)
    return sql.replace("?", "%s")


def alter_to_mysql(sql):
    """ALTER TABLE ... ADD COLUMN with MySQL types (MySQL 8 refuses a literal DEFAULT on TEXT)."""
    sql = re.sub(r"\bTEXT((?: NOT NULL)?) DEFAULT '([^']*)'", r"MEDIUMTEXT\1 DEFAULT ('\2')", sql)
    return re.sub(r"\bTEXT\b", "MEDIUMTEXT", sql)


def schema_to_mysql(script):
    """Yield CREATE TABLE statements MySQL accepts (it ignores inline REFERENCES)."""
    script = re.sub(r"--[^\n]*", "", script)
    for stmt in filter(str.strip, script.split(";")):
        keys = []
        for col, table, rule in re.findall(
            r"^\s*(\w+) [^\n]*?REFERENCES (\w+)\(id\)( ON DELETE (?:CASCADE|SET NULL))?", stmt, re.M
        ):
            keys.append(f"FOREIGN KEY ({col}) REFERENCES {table}(id){rule}")
        stmt = re.sub(r" REFERENCES \w+\(id\)( ON DELETE (CASCADE|SET NULL))?", "", stmt)
        stmt = stmt.replace("AUTOINCREMENT", "AUTO_INCREMENT")
        stmt = re.sub(
            r"TEXT( NOT NULL)? DEFAULT CURRENT_TIMESTAMP", r"VARCHAR(19)\1 DEFAULT (CURRENT_TIMESTAMP)", stmt
        )
        stmt = re.sub(
            r"\bTEXT((?: NOT NULL)?) DEFAULT '([^']*)'", r"MEDIUMTEXT\1 DEFAULT ('\2')", stmt
        )  # long text keeps its default
        stmt = re.sub(r"\bTEXT((?: NOT NULL)? UNIQUE)", r"VARCHAR(255)\1", stmt)  # only indexed text is short
        for group in re.findall(r"(?:PRIMARY KEY|UNIQUE) \(([^)]*)\)", stmt):  # indexed text needs a length
            for col in group.split(","):
                stmt = re.sub(rf"(\n\s*{col.strip()}\s+)TEXT\b", r"\1VARCHAR(150)", stmt)
        stmt = re.sub(r"\bTEXT\b", "MEDIUMTEXT", stmt)
        if keys:
            stmt = stmt.rstrip().rstrip(")").rstrip() + ",\n  " + ",\n  ".join(keys) + "\n)"
        yield stmt + " DEFAULT CHARSET=utf8mb4"


class Connection:
    def __init__(self):
        env = os.environ

        def number(v):
            return int(v) if v.is_finite() and v == v.to_integral_value() else float(v)

        conv = dict(conversions)
        conv[FIELD_TYPE.DECIMAL] = conv[FIELD_TYPE.NEWDECIMAL] = lambda s: number(Decimal(s))
        settings = {
            "host": env["TEMPO_MYSQL_HOST"],
            "port": int(env.get("TEMPO_MYSQL_PORT", "3306")),
            "user": env.get("TEMPO_MYSQL_USER", "root"),
            "password": env.get("TEMPO_MYSQL_PASSWORD", ""),
            "charset": "utf8mb4",
            "conv": conv,
        }
        name = env.get("TEMPO_MYSQL_DB", "tempo")
        if not re.fullmatch(r"\w+", name):
            raise RuntimeError("TEMPO_MYSQL_DB may only contain letters, digits and _")
        first = pymysql.connect(**settings)
        first.cursor().execute(f"CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4")
        first.close()
        self.conn = pymysql.connect(
            database=name, cursorclass=pymysql.cursors.DictCursor, client_flag=CLIENT.FOUND_ROWS, **settings
        )
        self.execute("SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED")

    def execute(self, sql, params=()):
        if sql.startswith("PRAGMA table_info"):
            table = re.search(r"\((\w+)\)", sql)[1]
            sql, params = (
                (
                    "SELECT column_name AS name FROM information_schema.columns "
                    "WHERE table_schema = DATABASE() AND table_name = ?"
                ),
                (table,),
            )
        if sql.startswith("ALTER TABLE"):
            sql = alter_to_mysql(sql)
        cur = self.conn.cursor()
        try:
            cur.execute(translate(sql, params), params or None)
        except pymysql.IntegrityError as e:
            raise sqlite3.IntegrityError(str(e)) from e
        return Result(cur)

    def executescript(self, script):
        for stmt in schema_to_mysql(script):
            self.execute(stmt)
        self.widen_old_text_columns(script)

    def widen_old_text_columns(self, script):
        """Tables made by an earlier version hold long text (descriptions, notes) in varchar(255): widen them."""
        for stmt in re.sub(r"--[^\n]*", "", script).split(";"):
            table = re.search(r"CREATE TABLE(?: IF NOT EXISTS)? (\w+)", stmt)
            for col, null, default in (
                re.findall(r"^\s*(\w+) TEXT( NOT NULL)? DEFAULT '([^']*)'", stmt, re.M) if table else []
            ):
                row = self.execute(
                    "SELECT data_type AS dt FROM information_schema.columns WHERE table_schema = DATABASE() "
                    "AND table_name = ? AND column_name = ?",
                    (table[1], col),
                ).fetchone()
                if row and row["dt"] == "varchar":
                    self.execute(
                        f"ALTER TABLE {table[1]} MODIFY {col} MEDIUMTEXT{null} DEFAULT ('{default}')"
                    )

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    def close(self):
        self.conn.close()

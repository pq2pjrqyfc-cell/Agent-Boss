"""SQLite-database med migrationer og serialiserbare transaktioner (BEGIN IMMEDIATE)."""
import contextlib
import pathlib
import sqlite3
import time

MIGRATIONS = pathlib.Path(__file__).resolve().parents[2] / "migrations"


def now() -> int:
    return int(time.time())


def connect(path: str) -> sqlite3.Connection:
    con = sqlite3.connect(path, isolation_level=None, timeout=30, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA busy_timeout = 30000")
    if path != ":memory:":
        con.execute("PRAGMA journal_mode = WAL")
    return con


def migrate(con: sqlite3.Connection) -> None:
    has = con.execute("SELECT name FROM sqlite_master WHERE name='schema_version'").fetchone()
    done = {r[0] for r in con.execute("SELECT version FROM schema_version")} if has else set()
    for f in sorted(MIGRATIONS.glob("*.sql")):
        v = int(f.name.split("_")[0])
        if v in done:
            continue
        con.executescript("BEGIN;" + f.read_text(encoding="utf-8") +
                          f";INSERT INTO schema_version VALUES ({v}, {now()});COMMIT;")


@contextlib.contextmanager
def tx(con: sqlite3.Connection):
    """Skrivetransaktion. BEGIN IMMEDIATE tager skrivelåsen med det samme, så to
    samtidige reservationer aldrig kan læse samme saldo (P03)."""
    con.execute("BEGIN IMMEDIATE")
    try:
        yield con
    except BaseException:
        con.execute("ROLLBACK")
        raise
    else:
        con.execute("COMMIT")


def backup(con: sqlite3.Connection, dest_path: str) -> None:
    dest = sqlite3.connect(dest_path)
    with dest:
        con.backup(dest)
    dest.close()


def restore(src_path: str, dest_path: str) -> sqlite3.Connection:
    src = sqlite3.connect(src_path)
    con = connect(dest_path)
    src.backup(con)
    src.close()
    return con

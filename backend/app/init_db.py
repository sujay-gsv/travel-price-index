"""Create tables and load the basket. Run with:  python -m app.init_db"""

from pathlib import Path

from app.db import transaction

DATABASE_DIR = Path(__file__).resolve().parents[2] / "database"


def main() -> None:
    with transaction() as conn:
        cur = conn.cursor()
        for name in ("schema.sql", "seed.sql"):
            sql = (DATABASE_DIR / name).read_text(encoding="utf-8")
            for statement in (s.strip() for s in sql.split(";")):
                if statement and not all(line.startswith("--") for line in statement.splitlines()):
                    cur.execute(statement)
            print(f"applied {name}")


if __name__ == "__main__":
    main()

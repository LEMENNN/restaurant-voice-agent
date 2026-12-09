"""Crée la base SQLite restaurant.db à partir du schéma et des données d'exemple.

Usage :
    python init_db.py          # crée la base si elle n'existe pas
    python init_db.py --reset  # supprime et recrée la base
"""

import argparse
import sqlite3
from pathlib import Path

DB_PATH = Path("restaurant.db")
SCHEMA = Path("database/schema.sql")
SEED = Path("database/seed.sql")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reset", action="store_true", help="recrée la base depuis zéro")
    args = parser.parse_args()

    if DB_PATH.exists():
        if not args.reset:
            print(f"{DB_PATH} existe déjà (utilisez --reset pour la recréer).")
            return
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    conn.executescript(SEED.read_text(encoding="utf-8"))
    conn.commit()
    conn.close()
    print(f"Base {DB_PATH} créée avec les données d'exemple.")


if __name__ == "__main__":
    main()

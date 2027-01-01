"""Prints what each of your queries returns: run `python -m ch13` from the python folder."""

import sqlite3

from ch13 import queries
from ch13.schema import create_database

QUERY_NAMES = [
    "CUSTOMERS_WITHOUT_ORDERS",
    "ORDER_COUNTS",
    "BIG_SPENDERS",
    "LATEST_TWO_ORDERS",
    "DAILY_REVENUE",
]


def main() -> None:
    conn = create_database()
    for name in QUERY_NAMES:
        sql = getattr(queries, name)
        print(f"-- {name}")
        if not sql.strip():
            print("   (not written yet)")
            continue
        try:
            for row in conn.execute(sql):
                print("  ", row)
        except sqlite3.Error as error:
            print("   SQL error:", error)


if __name__ == "__main__":
    main()

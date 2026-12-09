"""Part D: commit, rollback, failed transactions and context management.

Uses a temporary table so your actual posts are never changed.
"""
import psycopg

from database import get_connection


def show_rows(conn, label):
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM transaction_demo_posts ORDER BY id")
        print(label, cursor.fetchall())


def main():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TEMP TABLE transaction_demo_posts (
                    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    title TEXT NOT NULL
                ) ON COMMIT PRESERVE ROWS
            """)
        conn.commit()

        # 1. Explicit commit saves the first row in this temporary table.
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO transaction_demo_posts (title) VALUES (%s) RETURNING *",
                ("Committed post",),
            )
            print("RETURNING:", cursor.fetchone())
        conn.commit()
        show_rows(conn, "After commit:")
        conn.commit()  # End the transaction opened by SELECT.

        # 2. Explicit rollback discards the new row.
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO transaction_demo_posts (title) VALUES (%s)",
                ("Rolled back post",),
            )
        show_rows(conn, "Before rollback (same connection):")
        conn.rollback()
        show_rows(conn, "After rollback:")
        conn.commit()

        # 3. A constraint error aborts the entire active transaction.
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO transaction_demo_posts (title) VALUES (%s)",
                    ("Valid but not committed",),
                )
                cursor.execute(
                    "INSERT INTO transaction_demo_posts (title) VALUES (%s)",
                    (None,),
                )
            conn.commit()
        except psycopg.errors.NotNullViolation:
            print("NOT NULL violation: rolling back both inserts.")
            conn.rollback()
        show_rows(conn, "After failed transaction:")
        conn.commit()

        # 4. An explicit transaction context automatically rolls back on error.
        # Catch the exception OUTSIDE the transaction block.
        try:
            with conn.transaction():
                with conn.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO transaction_demo_posts (title) VALUES (%s)",
                        ("Context-managed insert",),
                    )
                    raise ValueError("Intentional failure for demonstration")
        except ValueError as error:
            print(error)
        show_rows(conn, "After automatic rollback:")
        # The outer connection block commits the last read and closes.

    print("Connection closed:", conn.closed)
    print("Temporary table removed when the connection closed.")


if __name__ == "__main__":
    main()

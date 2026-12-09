"""Part B: connections, cursors, tuple/dictionary rows, fetching methods."""
import psycopg
from psycopg.rows import tuple_row

from database import get_connection


def main():
    try:
        with get_connection() as conn:
            print("Connected to PostgreSQL!")
            query = "SELECT id, title FROM posts ORDER BY id"

            # Override the default dict_row just for this cursor.
            with conn.cursor(row_factory=tuple_row) as cursor:
                cursor.execute(query)
                print("Tuple rows:", cursor.fetchall())

            with conn.cursor() as cursor:
                cursor.execute(query)
                print("fetchone():", cursor.fetchone())
                print("fetchmany(2):", cursor.fetchmany(2))
                print("fetchall() remaining:", cursor.fetchall())
                print("fetchone() exhausted:", cursor.fetchone())

                # Re-executing the query resets the result position.
                cursor.execute(query)
                print("Dictionary rows:", cursor.fetchall())

                # Single parameter must be a sequence; an int stays an int.
                cursor.execute("SELECT * FROM posts WHERE id = %s", (1,))
                print("Parameterized query:", cursor.fetchone())

        print("Connection closed:", conn.closed)
    except psycopg.OperationalError:
        print("Connection failed. Check server, database name and credentials.")
        raise


if __name__ == "__main__":
    main()

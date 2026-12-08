"""Load, search and manage the API records stored in SQLite."""

import pandas as pd


TABLE = "records"


class EarthquakeRecord:
    """Keep one earthquake's values together as a record object."""

    def __init__(self, values):
        """Save the record values supplied by the Manage form."""
        self.values = dict(values)

    def to_dict(self):
        """Return the values in the format used by the database function."""
        return self.values.copy()


def load_csv(conn, csv_path):
    """Copy a CSV into the records table and return its row count."""
    df = pd.read_csv(csv_path)
    df.to_sql(TABLE, conn, if_exists="replace", index=False)
    return len(df)


def get_columns(conn):
    """Return the column names in the records table."""
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")
    return [column[0] for column in cur.description]


def get_all_records(conn):
    """Return all records as a DataFrame, including a row_id."""
    return pd.read_sql(f"SELECT rowid AS row_id, * FROM {TABLE}", conn)


def count_records(conn):
    """Return the number of records in the table."""
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {TABLE}")
    return cur.fetchone()[0]


def _check_column(conn, column):
    """Check a column name before it is used in a query."""
    if column not in get_columns(conn):
        raise ValueError(f"Unknown column: {column}")


def search_records(conn, column, text):
    """Find rows where the chosen column contains the search text."""
    _check_column(conn, column)
    sql = f"SELECT rowid AS row_id, * FROM {TABLE} WHERE {column} LIKE ?"
    return pd.read_sql(sql, conn, params=(f"%{text}%",))


def add_record(conn, record):
    """Insert one EarthquakeRecord into the records table."""
    values = record.to_dict()
    if not values:
        raise ValueError("Enter at least one value.")
    for column in values:
        _check_column(conn, column)

    names = ", ".join(values)
    marks = ", ".join("?" for _ in values)
    cur = conn.cursor()
    cur.execute(
        f"INSERT INTO {TABLE} ({names}) VALUES ({marks})",
        tuple(values.values()),
    )
    conn.commit()


def update_record(conn, row_id, column, value):
    """Update one value in one row. Return how many rows changed."""
    _check_column(conn, column)
    cur = conn.cursor()
    cur.execute(
        f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?",
        (value, row_id),
    )
    conn.commit()
    return cur.rowcount


def delete_record(conn, row_id):
    """Delete one row by row_id and return how many rows were deleted."""
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {TABLE} WHERE rowid = ?", (row_id,))
    conn.commit()
    return cur.rowcount

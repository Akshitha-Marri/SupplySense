
"""
SupplySense - PostgreSQL Database Manager

Connects Python to PostgreSQL and imports the cleaned
supply-chain dataset into the SupplySense database.
"""

import os
from io import StringIO
from pathlib import Path

import pandas as pd
import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv

from data_loader import load_data, validate_data


# ---------------------------------------------------------
# PROJECT CONFIGURATION
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(ENV_FILE)

TABLE_NAME = "supply_chain_data"


# ---------------------------------------------------------
# DATABASE CONNECTION
# ---------------------------------------------------------

def connect_to_database():
    """Connect to the SupplySense PostgreSQL database."""

    required_variables = [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
    ]

    missing_variables = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing_variables:
        raise ValueError(
            f"Missing database configuration: {missing_variables}"
        )

    connection = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )

    print("PostgreSQL connection established successfully!")

    return connection


# ---------------------------------------------------------
# DATA TYPE MAPPING
# ---------------------------------------------------------

def get_postgres_data_type(series):
    """Map pandas data types to PostgreSQL data types."""

    if pd.api.types.is_datetime64_any_dtype(series):
        return "TIMESTAMP"

    if pd.api.types.is_bool_dtype(series):
        return "BOOLEAN"

    if pd.api.types.is_integer_dtype(series):
        return "BIGINT"

    if pd.api.types.is_float_dtype(series):
        return "DOUBLE PRECISION"

    return "TEXT"


# ---------------------------------------------------------
# CREATE DATABASE TABLE
# ---------------------------------------------------------

def create_table(connection, df):
    """Create the supply-chain analytics table."""

    column_definitions = []

    for column in df.columns:
        postgres_type = get_postgres_data_type(df[column])

        column_definitions.append(
            sql.SQL("{} {}").format(
                sql.Identifier(column),
                sql.SQL(postgres_type),
            )
        )

    create_query = sql.SQL(
        "CREATE TABLE IF NOT EXISTS {} ({})"
    ).format(
        sql.Identifier(TABLE_NAME),
        sql.SQL(", ").join(column_definitions),
    )

    with connection.cursor() as cursor:
        cursor.execute(create_query)

    connection.commit()

    print(f"Table '{TABLE_NAME}' is ready!")


# ---------------------------------------------------------
# IMPORT CLEANED DATASET
# ---------------------------------------------------------

def import_cleaned_data(connection, df):
    """
    Import all cleaned records into PostgreSQL.

    The dedicated analytics table is refreshed on each run.
    """

    print("\nPreparing dataset for PostgreSQL import...")

    csv_buffer = StringIO()

    df.to_csv(
        csv_buffer,
        index=False,
        header=True,
        na_rep="",
        date_format="%Y-%m-%d %H:%M:%S",
    )

    csv_buffer.seek(0)

    columns = sql.SQL(", ").join(
        sql.Identifier(column)
        for column in df.columns
    )

    copy_query = sql.SQL(
        """
        COPY {} ({})
        FROM STDIN
        WITH (FORMAT CSV, HEADER TRUE, NULL '')
        """
    ).format(
        sql.Identifier(TABLE_NAME),
        columns,
    )

    with connection.cursor() as cursor:

        # Refresh this dedicated analytics table.
        cursor.execute(
            sql.SQL("TRUNCATE TABLE {}").format(
                sql.Identifier(TABLE_NAME)
            )
        )

        cursor.copy_expert(
            copy_query.as_string(connection),
            csv_buffer,
        )

        imported_rows = cursor.rowcount

    connection.commit()

    print("Dataset imported successfully!")
    print(f"Imported records: {imported_rows:,}")

    return imported_rows


# ---------------------------------------------------------
# VERIFY DATABASE IMPORT
# ---------------------------------------------------------

def verify_import(connection):
    """Verify the number of records stored in PostgreSQL."""

    query = sql.SQL(
        "SELECT COUNT(*) FROM {}"
    ).format(
        sql.Identifier(TABLE_NAME)
    )

    with connection.cursor() as cursor:
        cursor.execute(query)
        total_rows = cursor.fetchone()[0]

    print("\nDATABASE IMPORT VERIFICATION")
    print("-" * 45)
    print(f"Database table: {TABLE_NAME}")
    print(f"Records stored: {total_rows:,}")

    return total_rows


# ---------------------------------------------------------
# MAIN EXECUTION
# ---------------------------------------------------------

def main():

    print("=" * 65)
    print("SUPPLYSENSE - POSTGRESQL DATABASE INTEGRATION")
    print("=" * 65)

    connection = None

    try:
        print("\n1. Loading cleaned dataset...")

        df = load_data()
        validate_data(df)

        print(f"Dataset loaded: {len(df):,} rows")
        print(f"Dataset columns: {len(df.columns)}")

        print("\n2. Connecting to PostgreSQL...")

        connection = connect_to_database()

        print("\n3. Creating database table...")

        create_table(connection, df)

        print("\n4. Importing cleaned dataset...")

        import_cleaned_data(connection, df)

        print("\n5. Verifying database records...")

        database_rows = verify_import(connection)

        if database_rows != len(df):
            raise ValueError(
                "Database row count does not match cleaned dataset!"
            )

        print("\n" + "=" * 65)
        print("SUPPLYSENSE DATABASE INTEGRATION COMPLETED!")
        print("=" * 65)

    except Exception as error:

        if connection is not None:
            connection.rollback()

        print(f"\nDATABASE INTEGRATION FAILED: {error}")
        raise

    finally:

        if connection is not None:
            connection.close()
            print("\nPostgreSQL connection closed.")


if __name__ == "__main__":
    main()

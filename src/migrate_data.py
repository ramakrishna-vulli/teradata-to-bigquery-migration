from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import col


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CUSTOMER_SOURCE = (
    PROJECT_ROOT
    / "data"
    / "customer_source.csv"
)

TRANSACTION_SOURCE = (
    PROJECT_ROOT
    / "data"
    / "transaction_source.csv"
)

CUSTOMER_TARGET = (
    PROJECT_ROOT
    / "data"
    / "customer_target.csv"
)

TRANSACTION_TARGET = (
    PROJECT_ROOT
    / "data"
    / "transaction_target.csv"
)


def create_spark_session():
    """Create a local Spark session."""

    return (
        SparkSession.builder
        .appName("TeradataToBigQueryMigration")
        .master("local[*]")
        .getOrCreate()
    )


def transform_customers(spark):
    """Read and transform customer source data."""

    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(CUSTOMER_SOURCE))
    )

    transformed_df = df.select(
        col("CUSTOMER_ID")
        .cast("long")
        .alias("customer_id"),

        col("CUSTOMER_NAME")
        .alias("customer_name"),

        col("EMAIL")
        .alias("email"),

        col("ACCOUNT_BALANCE")
        .cast("decimal(18,2)")
        .alias("account_balance"),

        col("CREATED_DATE")
        .cast("date")
        .alias("created_date"),
    )

    return transformed_df


def transform_transactions(spark):
    """Read and transform transaction source data."""

    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(TRANSACTION_SOURCE))
    )

    transformed_df = df.select(
        col("TRANSACTION_ID")
        .cast("long")
        .alias("transaction_id"),

        col("CUSTOMER_ID")
        .cast("long")
        .alias("customer_id"),

        col("TRANSACTION_AMOUNT")
        .cast("decimal(18,2)")
        .alias("transaction_amount"),

        col("TRANSACTION_DATE")
        .cast("date")
        .alias("transaction_date"),

        col("TRANSACTION_TS")
        .cast("timestamp")
        .alias("transaction_ts"),
    )

    return transformed_df


def write_csv(df, output_path):
    """
    Write a small final migration DataFrame using
    Python's CSV writer.

    PySpark is used for all transformations.
    Python handles the local Windows output to
    avoid the Hadoop winutils dependency.
    """

    import csv

    rows = df.collect()

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        output_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow(df.columns)

        for row in rows:
            writer.writerow(row)


def migrate_customers(spark):
    """Migrate customer data using PySpark."""

    transformed_df = transform_customers(
        spark
    )

    row_count = transformed_df.count()

    write_csv(
        transformed_df,
        CUSTOMER_TARGET
    )

    return row_count


def migrate_transactions(spark):
    """Migrate transaction data using PySpark."""

    transformed_df = transform_transactions(
        spark
    )

    row_count = transformed_df.count()

    write_csv(
        transformed_df,
        TRANSACTION_TARGET
    )

    return row_count


def main():

    spark = create_spark_session()

    try:

        print(
            "Starting PySpark Teradata to BigQuery migration..."
        )

        customer_count = migrate_customers(
            spark
        )

        print(
            f"Customers migrated: "
            f"{customer_count}"
        )

        transaction_count = migrate_transactions(
            spark
        )

        print(
            f"Transactions migrated: "
            f"{transaction_count}"
        )

        print()
        print(
            "PySpark migration transformation "
            "completed successfully."
        )

    finally:

        spark.stop()


if __name__ == "__main__":
    main()
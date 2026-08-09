from src.migrate_data import (
    create_spark_session,
    transform_customers,
    transform_transactions,
)


def test_customer_transformation():
    spark = create_spark_session()

    try:
        df = transform_customers(spark)

        assert df.count() == 5

        assert df.columns == [
            "customer_id",
            "customer_name",
            "email",
            "account_balance",
            "created_date",
        ]

        row = (
            df.filter(
                df.customer_id == 1001
            )
            .collect()[0]
        )

        assert row["customer_id"] == 1001
        assert row["customer_name"] == "Ravi Kumar"
        assert row["account_balance"] == 25000.50

    finally:
        spark.stop()


def test_transaction_transformation():
    spark = create_spark_session()

    try:
        df = transform_transactions(spark)

        assert df.count() == 10

        assert df.columns == [
            "transaction_id",
            "customer_id",
            "transaction_amount",
            "transaction_date",
            "transaction_ts",
        ]

        row = (
            df.filter(
                df.transaction_id == 50001
            )
            .collect()[0]
        )

        assert row["transaction_id"] == 50001
        assert row["customer_id"] == 1001
        assert row["transaction_amount"] == 2500.00

    finally:
        spark.stop()
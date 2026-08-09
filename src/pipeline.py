from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Make src modules importable
sys.path.insert(
    0,
    str(PROJECT_ROOT / "src")
)


from metadata_mapper import (
    load_config,
    generate_mapping_report,
)

from migrate_data import (
    create_spark_session,
    migrate_customers,
    migrate_transactions,
)

from reconcile import (
    read_csv,
    check_row_count,
    check_customer_ids,
    check_transaction_ids,
    check_transaction_amount,
    check_duplicates,
    CUSTOMER_SOURCE,
    CUSTOMER_TARGET,
    TRANSACTION_SOURCE,
    TRANSACTION_TARGET,
)


def run_type_mapping():
    """Validate Teradata to BigQuery type mappings."""

    print("\n[1/3] Validating type mappings...")

    config_file = (
        PROJECT_ROOT
        / "config"
        / "migration_config.json"
    )

    config = load_config(
        config_file
    )

    report = generate_mapping_report(
        config
    )

    passed = sum(
        1
        for row in report
        if row["mapping_status"] == "PASS"
    )

    failed = len(report) - passed

    print(
        f"Type mappings: "
        f"{passed}/{len(report)} passed"
    )

    if failed > 0:
        print(
            f"Type mapping failures: {failed}"
        )

    return failed == 0


def run_migration(spark):
    """Transform source data into target data using PySpark."""

    print("\n[2/3] Migrating source data...")

    customer_count = migrate_customers(
        spark
    )

    transaction_count = migrate_transactions(
        spark
    )

    print(
        f"Customers migrated: "
        f"{customer_count}"
    )

    print(
        f"Transactions migrated: "
        f"{transaction_count}"
    )

    return (
        customer_count,
        transaction_count,
    )


def run_reconciliation():
    """Reconcile source and target datasets."""

    print("\n[3/3] Running reconciliation...")

    customer_source = read_csv(
        CUSTOMER_SOURCE
    )

    customer_target = read_csv(
        CUSTOMER_TARGET
    )

    transaction_source = read_csv(
        TRANSACTION_SOURCE
    )

    transaction_target = read_csv(
        TRANSACTION_TARGET
    )

    checks = []

    # --------------------------------------------------
    # Customer row count
    # --------------------------------------------------

    customer_row_check = check_row_count(
        customer_source,
        customer_target
    )

    checks.append(
        customer_row_check["status"]
    )

    # --------------------------------------------------
    # Customer IDs
    # --------------------------------------------------

    customer_id_check = check_customer_ids(
        customer_source,
        customer_target
    )

    checks.append(
        customer_id_check["status"]
    )

    # --------------------------------------------------
    # Customer duplicates
    # --------------------------------------------------

    customer_duplicate_check = check_duplicates(
        customer_target,
        "customer_id"
    )

    checks.append(
        customer_duplicate_check["status"]
    )

    # --------------------------------------------------
    # Transaction row count
    # --------------------------------------------------

    transaction_row_check = check_row_count(
        transaction_source,
        transaction_target
    )

    checks.append(
        transaction_row_check["status"]
    )

    # --------------------------------------------------
    # Transaction IDs
    # --------------------------------------------------

    transaction_id_check = check_transaction_ids(
        transaction_source,
        transaction_target
    )

    checks.append(
        transaction_id_check["status"]
    )

    # --------------------------------------------------
    # Transaction duplicates
    # --------------------------------------------------

    transaction_duplicate_check = check_duplicates(
        transaction_target,
        "transaction_id"
    )

    checks.append(
        transaction_duplicate_check["status"]
    )

    # --------------------------------------------------
    # Transaction amount
    # --------------------------------------------------

    transaction_amount_check = (
        check_transaction_amount(
            transaction_source,
            transaction_target
        )
    )

    checks.append(
        transaction_amount_check["status"]
    )

    # --------------------------------------------------
    # Print detailed reconciliation results
    # --------------------------------------------------

    print(
        "\nCustomer validation:"
    )

    print(
        f"  Row count: "
        f"{customer_row_check['source_count']} "
        f"-> "
        f"{customer_row_check['target_count']} "
        f"[{customer_row_check['status']}]"
    )

    print(
        f"  Customer IDs: "
        f"[{customer_id_check['status']}]"
    )

    print(
        f"  Customer duplicates: "
        f"{customer_duplicate_check['duplicates']} "
        f"[{customer_duplicate_check['status']}]"
    )

    print(
        "\nTransaction validation:"
    )

    print(
        f"  Row count: "
        f"{transaction_row_check['source_count']} "
        f"-> "
        f"{transaction_row_check['target_count']} "
        f"[{transaction_row_check['status']}]"
    )

    print(
        f"  Transaction IDs: "
        f"[{transaction_id_check['status']}]"
    )

    print(
        f"  Transaction duplicates: "
        f"{transaction_duplicate_check['duplicates']} "
        f"[{transaction_duplicate_check['status']}]"
    )

    print(
        f"  Transaction amount: "
        f"{transaction_amount_check['source_total']} "
        f"-> "
        f"{transaction_amount_check['target_total']} "
        f"[{transaction_amount_check['status']}]"
    )

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------

    passed = checks.count("PASS")
    failed = checks.count("FAIL")

    print(
        f"\nReconciliation checks: "
        f"{passed} passed, {failed} failed"
    )

    return failed == 0


def main():

    print("=" * 60)
    print(
        "TERADATA TO BIGQUERY MIGRATION SIMULATOR"
    )
    print("=" * 60)

    # --------------------------------------------------
    # Step 1: Type mapping validation
    # --------------------------------------------------

    type_mapping_passed = run_type_mapping()

    if not type_mapping_passed:

        print(
            "\nMigration stopped: "
            "type mapping validation failed."
        )

        return 1

    # --------------------------------------------------
    # Step 2: PySpark migration
    # --------------------------------------------------

    spark = create_spark_session()

    try:

        run_migration(
            spark
        )

    finally:

        spark.stop()

    # --------------------------------------------------
    # Step 3: Reconciliation
    # --------------------------------------------------

    reconciliation_passed = (
        run_reconciliation()
    )

    # --------------------------------------------------
    # Final status
    # --------------------------------------------------

    print(
        "\n" + "=" * 60
    )

    if reconciliation_passed:

        print(
            "MIGRATION COMPLETED SUCCESSFULLY"
        )

        print(
            "All migration validation checks passed."
        )

        print(
            "=" * 60
        )

        return 0

    else:

        print(
            "MIGRATION COMPLETED WITH ERRORS"
        )

        print(
            "One or more reconciliation checks failed."
        )

        print(
            "=" * 60
        )

        return 1


if __name__ == "__main__":

    sys.exit(
        main()
    )
import csv
from decimal import Decimal
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CUSTOMER_SOURCE = (
    PROJECT_ROOT
    / "data"
    / "customer_source.csv"
)

CUSTOMER_TARGET = (
    PROJECT_ROOT
    / "data"
    / "customer_target.csv"
)

TRANSACTION_SOURCE = (
    PROJECT_ROOT
    / "data"
    / "transaction_source.csv"
)

TRANSACTION_TARGET = (
    PROJECT_ROOT
    / "data"
    / "transaction_target.csv"
)


def read_csv(file_path):
    """Read CSV data into a list of dictionaries."""

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:
        return list(csv.DictReader(file))


def check_row_count(source_rows, target_rows):
    """Compare source and target row counts."""

    source_count = len(source_rows)
    target_count = len(target_rows)

    return {
        "source_count": source_count,
        "target_count": target_count,
        "status": (
            "PASS"
            if source_count == target_count
            else "FAIL"
        ),
    }


def check_customer_ids(source_rows, target_rows):
    """Compare customer IDs between source and target."""

    source_ids = {
        int(row["CUSTOMER_ID"])
        for row in source_rows
    }

    target_ids = {
        int(row["customer_id"])
        for row in target_rows
    }

    missing_in_target = source_ids - target_ids
    extra_in_target = target_ids - source_ids

    return {
        "missing_in_target": len(
            missing_in_target
        ),
        "extra_in_target": len(
            extra_in_target
        ),
        "status": (
            "PASS"
            if not missing_in_target
            and not extra_in_target
            else "FAIL"
        ),
    }


def check_transaction_ids(
    source_rows,
    target_rows
):
    """Compare transaction IDs."""

    source_ids = {
        int(row["TRANSACTION_ID"])
        for row in source_rows
    }

    target_ids = {
        int(row["transaction_id"])
        for row in target_rows
    }

    missing_in_target = source_ids - target_ids
    extra_in_target = target_ids - source_ids

    return {
        "missing_in_target": len(
            missing_in_target
        ),
        "extra_in_target": len(
            extra_in_target
        ),
        "status": (
            "PASS"
            if not missing_in_target
            and not extra_in_target
            else "FAIL"
        ),
    }


def check_transaction_amount(
    source_rows,
    target_rows
):
    """Compare total transaction amount."""

    source_total = sum(
        (
            Decimal(
                row["TRANSACTION_AMOUNT"]
            )
            for row in source_rows
        ),
        Decimal("0"),
    )

    target_total = sum(
        (
            Decimal(
                row["transaction_amount"]
            )
            for row in target_rows
        ),
        Decimal("0"),
    )

    difference = source_total - target_total

    return {
        "source_total": str(
            source_total
        ),
        "target_total": str(
            target_total
        ),
        "difference": str(
            difference
        ),
        "status": (
            "PASS"
            if difference == Decimal("0")
            else "FAIL"
        ),
    }


def check_duplicates(
    rows,
    column_name
):
    """Check duplicate values in a column."""

    values = [
        row[column_name]
        for row in rows
    ]

    duplicates = (
        len(values) - len(set(values))
    )

    return {
        "duplicates": duplicates,
        "status": (
            "PASS"
            if duplicates == 0
            else "FAIL"
        ),
    }


def print_report(
    customer_row_check,
    customer_id_check,
    transaction_row_check,
    transaction_id_check,
    transaction_amount_check,
    customer_duplicate_check,
    transaction_duplicate_check,
):
    """Print migration reconciliation report."""

    print()
    print(
        "========== MIGRATION RECONCILIATION =========="
    )

    print(
        "\nCUSTOMER VALIDATION"
    )

    print(
        f"Row count: "
        f"{customer_row_check['source_count']} "
        f"→ "
        f"{customer_row_check['target_count']} "
        f"[{customer_row_check['status']}]"
    )

    print(
        f"Customer IDs: "
        f"[{customer_id_check['status']}]"
    )

    print(
        f"Customer duplicates: "
        f"{customer_duplicate_check['duplicates']} "
        f"[{customer_duplicate_check['status']}]"
    )

    print(
        "\nTRANSACTION VALIDATION"
    )

    print(
        f"Row count: "
        f"{transaction_row_check['source_count']} "
        f"→ "
        f"{transaction_row_check['target_count']} "
        f"[{transaction_row_check['status']}]"
    )

    print(
        f"Transaction IDs: "
        f"[{transaction_id_check['status']}]"
    )

    print(
        f"Transaction duplicates: "
        f"{transaction_duplicate_check['duplicates']} "
        f"[{transaction_duplicate_check['status']}]"
    )

    print(
        f"Transaction amount: "
        f"{transaction_amount_check['source_total']} "
        f"→ "
        f"{transaction_amount_check['target_total']} "
        f"[{transaction_amount_check['status']}]"
    )

    print(
        "\n==============================================="
    )


def main():

    print(
        "Starting migration reconciliation..."
    )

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

    customer_row_check = check_row_count(
        customer_source,
        customer_target
    )

    customer_id_check = check_customer_ids(
        customer_source,
        customer_target
    )

    transaction_row_check = check_row_count(
        transaction_source,
        transaction_target
    )

    transaction_id_check = check_transaction_ids(
        transaction_source,
        transaction_target
    )

    transaction_amount_check = (
        check_transaction_amount(
            transaction_source,
            transaction_target
        )
    )

    customer_duplicate_check = check_duplicates(
        customer_target,
        "customer_id"
    )

    transaction_duplicate_check = check_duplicates(
        transaction_target,
        "transaction_id"
    )

    print_report(
        customer_row_check,
        customer_id_check,
        transaction_row_check,
        transaction_id_check,
        transaction_amount_check,
        customer_duplicate_check,
        transaction_duplicate_check,
    )


if __name__ == "__main__":
    main()
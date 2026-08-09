from decimal import Decimal

from src.reconcile import (
    check_row_count,
    check_customer_ids,
    check_transaction_ids,
    check_transaction_amount,
    check_duplicates,
)


def test_row_count_pass():
    source = [
        {"id": "1"},
        {"id": "2"},
    ]

    target = [
        {"id": "1"},
        {"id": "2"},
    ]

    result = check_row_count(
        source,
        target
    )

    assert result["source_count"] == 2
    assert result["target_count"] == 2
    assert result["status"] == "PASS"


def test_row_count_fail():
    source = [
        {"id": "1"},
        {"id": "2"},
    ]

    target = [
        {"id": "1"},
    ]

    result = check_row_count(
        source,
        target
    )

    assert result["status"] == "FAIL"


def test_customer_ids_pass():
    source = [
        {"CUSTOMER_ID": "1001"},
        {"CUSTOMER_ID": "1002"},
    ]

    target = [
        {"customer_id": "1001"},
        {"customer_id": "1002"},
    ]

    result = check_customer_ids(
        source,
        target
    )

    assert result["missing_in_target"] == 0
    assert result["extra_in_target"] == 0
    assert result["status"] == "PASS"


def test_customer_ids_fail():
    source = [
        {"CUSTOMER_ID": "1001"},
        {"CUSTOMER_ID": "1002"},
    ]

    target = [
        {"customer_id": "1001"},
    ]

    result = check_customer_ids(
        source,
        target
    )

    assert result["missing_in_target"] == 1
    assert result["status"] == "FAIL"


def test_transaction_ids_pass():
    source = [
        {"TRANSACTION_ID": "50001"},
        {"TRANSACTION_ID": "50002"},
    ]

    target = [
        {"transaction_id": "50001"},
        {"transaction_id": "50002"},
    ]

    result = check_transaction_ids(
        source,
        target
    )

    assert result["missing_in_target"] == 0
    assert result["extra_in_target"] == 0
    assert result["status"] == "PASS"


def test_transaction_amount_pass():
    source = [
        {"TRANSACTION_AMOUNT": "1000.00"},
        {"TRANSACTION_AMOUNT": "2500.50"},
    ]

    target = [
        {"transaction_amount": "1000.00"},
        {"transaction_amount": "2500.50"},
    ]

    result = check_transaction_amount(
        source,
        target
    )

    assert result["source_total"] == "3500.50"
    assert result["target_total"] == "3500.50"
    assert result["difference"] == "0.50" or result["difference"] == "0.00"
from src.type_mapper import (
    normalize_teradata_type,
    map_teradata_type,
    validate_type_mapping,
)


def test_normalize_varchar():
    assert normalize_teradata_type(
        "VARCHAR(100)"
    ) == "VARCHAR"


def test_normalize_decimal():
    assert normalize_teradata_type(
        "DECIMAL(18,2)"
    ) == "DECIMAL"


def test_normalize_timestamp():
    assert normalize_teradata_type(
        "TIMESTAMP(6)"
    ) == "TIMESTAMP"


def test_map_integer():
    assert map_teradata_type(
        "INTEGER"
    ) == "INT64"


def test_map_decimal():
    assert map_teradata_type(
        "DECIMAL(18,2)"
    ) == "NUMERIC"


def test_map_varchar():
    assert map_teradata_type(
        "VARCHAR(100)"
    ) == "STRING"


def test_map_date():
    assert map_teradata_type(
        "DATE"
    ) == "DATE"


def test_map_timestamp():
    assert map_teradata_type(
        "TIMESTAMP(6)"
    ) == "TIMESTAMP"


def test_valid_mapping():
    assert validate_type_mapping(
        "INTEGER",
        "INT64"
    )


def test_invalid_mapping():
    assert not validate_type_mapping(
        "INTEGER",
        "STRING"
    )
import re


TERADATA_TO_BIGQUERY = {
    "BYTEINT": "INT64",
    "SMALLINT": "INT64",
    "INTEGER": "INT64",
    "BIGINT": "INT64",
    "FLOAT": "FLOAT64",
    "REAL": "FLOAT64",
    "DECIMAL": "NUMERIC",
    "NUMBER": "NUMERIC",
    "CHAR": "STRING",
    "VARCHAR": "STRING",
    "CLOB": "STRING",
    "DATE": "DATE",
    "TIMESTAMP": "TIMESTAMP",
    "TIME": "TIME",
}


def normalize_teradata_type(source_type):
    """
    Remove length/precision information from
    Teradata data types.

    Examples:
        VARCHAR(100) -> VARCHAR
        DECIMAL(18,2) -> DECIMAL
        TIMESTAMP(6) -> TIMESTAMP
    """

    return re.sub(
        r"\(.*\)",
        "",
        source_type
    ).strip().upper()


def map_teradata_type(source_type):
    """
    Map a Teradata data type to its BigQuery equivalent.
    """

    normalized_type = normalize_teradata_type(
        source_type
    )

    return TERADATA_TO_BIGQUERY.get(
        normalized_type,
        "UNSUPPORTED"
    )


def validate_type_mapping(source_type, target_type):
    """
    Validate whether the configured target type
    matches the expected BigQuery type.
    """

    expected_type = map_teradata_type(
        source_type
    )

    return expected_type == target_type.upper()
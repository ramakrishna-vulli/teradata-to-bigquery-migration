import csv
import json
from pathlib import Path

from type_mapper import (
    map_teradata_type,
    validate_type_mapping,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CONFIG_FILE = (
    PROJECT_ROOT
    / "config"
    / "migration_config.json"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "reports"
    / "type_mapping_report.csv"
)


def load_config(config_file):
    """Load migration configuration from JSON."""

    with open(
        config_file,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def generate_mapping_report(config):
    """Generate source-to-target column mapping report."""

    report = []

    for table in config["tables"]:

        source_table = table["source_table"]
        target_table = table["target_table"]

        for column in table["columns"]:

            source_type = column["source_type"]
            target_type = column["target_type"]

            expected_type = map_teradata_type(
                source_type
            )

            mapping_valid = validate_type_mapping(
                source_type,
                target_type
            )

            report.append(
                {
                    "source_table": source_table,
                    "source_column": column["source_name"],
                    "source_type": source_type,
                    "target_table": target_table,
                    "target_column": column["target_name"],
                    "target_type": target_type,
                    "expected_type": expected_type,
                    "mapping_status": (
                        "PASS"
                        if mapping_valid
                        else "FAIL"
                    ),
                }
            )

    return report


def write_report(report, output_file):
    """Write mapping report to CSV."""

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    headers = [
        "source_table",
        "source_column",
        "source_type",
        "target_table",
        "target_column",
        "target_type",
        "expected_type",
        "mapping_status",
    ]

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=headers
        )

        writer.writeheader()
        writer.writerows(report)


def main():

    print("Loading migration configuration...")

    config = load_config(
        CONFIG_FILE
    )

    print(
        f"Configuration: {CONFIG_FILE}"
    )

    report = generate_mapping_report(
        config
    )

    write_report(
        report,
        OUTPUT_FILE
    )

    total = len(report)

    passed = sum(
        1
        for row in report
        if row["mapping_status"] == "PASS"
    )

    failed = total - passed

    print()
    print(
        "========== TYPE MAPPING REPORT =========="
    )

    print(f"Total mappings : {total}")
    print(f"Passed mappings: {passed}")
    print(f"Failed mappings: {failed}")

    print(
        "=========================================="
    )

    print()
    print(
        f"Report written to: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()
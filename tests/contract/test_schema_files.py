from pathlib import Path
import json

from jsonschema import Draft202012Validator
from jsonschema import FormatChecker


SCHEMA_TO_SAMPLE = {
    "pd_event.schema.json": "pd_event.json",
    "asset_inventory.schema.json": "asset_inventory_record.json",
    "topology_reference.schema.json": "topology_reference.json",
    "health_inference.schema.json": "health_inference.json",
}


def test_schema_files_exist_and_parse() -> None:
    files = list(Path("data/schemas").glob("*.json"))
    assert files
    for path in files:
        json.loads(path.read_text())


def test_schema_files_are_valid_draft_2020_12_schemas() -> None:
    for path in Path("data/schemas").glob("*.json"):
        schema = json.loads(path.read_text())
        Draft202012Validator.check_schema(schema)


def test_samples_validate_against_their_schemas() -> None:
    for schema_name, sample_name in SCHEMA_TO_SAMPLE.items():
        schema = json.loads(Path("data/schemas", schema_name).read_text())
        sample = json.loads(Path("data/samples", sample_name).read_text())
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(sample)

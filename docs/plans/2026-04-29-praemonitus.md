# Praemonitus Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build the first Praemonitus repository milestone with normalized contracts, architecture docs, a testbook, and a deterministic PoC skeleton.

**Architecture:** The system is organized as a linear pipeline: ingestion, mapping, profiling, degradation, inference, and reporting. The first implementation uses schema-validated inputs and deterministic rules so that behavior is explainable and testable before ML-specific assumptions are locked.

**Tech Stack:** Python 3.11, pytest, JSON Schema-style contract artifacts, Markdown documentation

---

### Task 1: Repository Baseline

**Files:**
- Create: `README.md`
- Create: `.gitignore`
- Create: `pyproject.toml`
- Create: `src/praemonitus/__init__.py`
- Test: `tests/contract/test_import.py`

**Step 1: Write the failing test**

```python
from praemonitus import __version__


def test_package_exposes_version() -> None:
    assert __version__ == "0.1.0"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/contract/test_import.py -v`
Expected: FAIL with import or attribute error.

**Step 3: Write minimal implementation**

```python
__version__ = "0.1.0"
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/contract/test_import.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add README.md .gitignore pyproject.toml src/praemonitus/__init__.py tests/contract/test_import.py
git commit -m "chore: initialize praemonitus repository"
```

### Task 2: Normalized Contract Drafts

**Files:**
- Create: `data/schemas/pd_event.schema.json`
- Create: `data/schemas/asset_inventory.schema.json`
- Create: `data/schemas/topology_reference.schema.json`
- Create: `data/schemas/health_inference.schema.json`
- Test: `tests/contract/test_schema_files.py`

**Step 1: Write the failing test**

```python
from pathlib import Path
import json


def test_schema_files_exist_and_parse() -> None:
    for path in Path("data/schemas").glob("*.json"):
        json.loads(path.read_text())
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/contract/test_schema_files.py -v`
Expected: FAIL because schema files do not yet exist.

**Step 3: Write minimal implementation**

Create parseable schema drafts with required fields for identifiers, timestamps, confidence values, and output metadata.

**Step 4: Run test to verify it passes**

Run: `pytest tests/contract/test_schema_files.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add data/schemas tests/contract/test_schema_files.py
git commit -m "feat: add initial data contract drafts"
```

### Task 3: Asset Mapping PoC Stub

**Files:**
- Create: `src/praemonitus/mapping/models.py`
- Create: `src/praemonitus/mapping/service.py`
- Test: `tests/contract/test_mapping_service.py`

**Step 1: Write the failing test**

```python
from praemonitus.mapping.service import map_event_to_asset


def test_map_event_to_asset_returns_confidence_payload() -> None:
    result = map_event_to_asset(
        event={"source_id": "MU-01", "bay_id": "BAY-01"},
        topology={"measurement_points": {"MU-01": {"candidate_assets": ["TX-01"]}}},
    )
    assert result["asset_candidates"][0]["asset_id"] == "TX-01"
    assert "mapping_confidence" in result
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/contract/test_mapping_service.py -v`
Expected: FAIL because the service does not exist.

**Step 3: Write minimal implementation**

Implement deterministic lookup by explicit measurement point and emit ranked candidate assets with explanation metadata.

**Step 4: Run test to verify it passes**

Run: `pytest tests/contract/test_mapping_service.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/praemonitus/mapping tests/contract/test_mapping_service.py
git commit -m "feat: add mapping service stub"
```

### Task 4: Profiling, Degradation, and Inference Stubs

**Files:**
- Create: `src/praemonitus/profiling/service.py`
- Create: `src/praemonitus/degradation/service.py`
- Create: `src/praemonitus/inference/service.py`
- Test: `tests/integration/test_pipeline_stub.py`

**Step 1: Write the failing test**

```python
from praemonitus.mapping.service import map_event_to_asset
from praemonitus.profiling.service import build_asset_profile
from praemonitus.degradation.service import infer_degradation_state
from praemonitus.inference.service import infer_health


def test_pipeline_stub_produces_health_index() -> None:
    mapping = map_event_to_asset(
        event={"source_id": "MU-01", "bay_id": "BAY-01", "magnitude_index": 0.8},
        topology={"measurement_points": {"MU-01": {"candidate_assets": ["TX-01"]}}},
    )
    profile = build_asset_profile("TX-01", [mapping])
    degradation = infer_degradation_state(profile, {"asset_class": "transformer"})
    health = infer_health(profile, degradation)
    assert "health_index" in health
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/integration/test_pipeline_stub.py -v`
Expected: FAIL because the downstream services do not exist.

**Step 3: Write minimal implementation**

Add deterministic placeholder logic that converts profile severity into a degradation band and health score.

**Step 4: Run test to verify it passes**

Run: `pytest tests/integration/test_pipeline_stub.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/praemonitus/profiling src/praemonitus/degradation src/praemonitus/inference tests/integration/test_pipeline_stub.py
git commit -m "feat: add deterministic pipeline stubs"
```

### Task 5: Technical Specification and Testbook

**Files:**
- Create: `docs/specs/functional-specification.md`
- Create: `docs/architecture/technical-architecture.md`
- Create: `docs/testbook/acceptance-testbook.md`
- Create: `docs/source-material/source-summary.md`

**Step 1: Write the failing test**

Use a manual checklist:

- functional spec defines the four core functions
- architecture defines pipeline stages and boundaries
- testbook includes happy path, ambiguity, sparse data, and invalid input cases

**Step 2: Run the check to verify it fails**

Inspect: files do not yet exist.
Expected: FAIL

**Step 3: Write minimal implementation**

Create the documents with explicit assumptions, open risks, and acceptance scenarios.

**Step 4: Run the check to verify it passes**

Inspect: all documents exist and cover the required topics.
Expected: PASS

**Step 5: Commit**

```bash
git add docs/specs docs/architecture docs/testbook docs/source-material
git commit -m "docs: add specifications architecture and testbook"
```

### Task 6: Codex Kickoff Prompt

**Files:**
- Create: `docs/plans/codex-kickoff-prompt.md`

**Step 1: Write the prompt**

Create a prompt that tells Codex to:

- review the repository docs first
- work from contracts and tests
- implement deterministic stubs before predictive sophistication
- preserve explainability and confidence outputs
- treat unresolved assumptions as documented gaps, not silent guesses

**Step 2: Verify usefulness**

Manual check: a new Codex session should be able to start implementation with no extra context.

**Step 3: Commit**

```bash
git add docs/plans/codex-kickoff-prompt.md
git commit -m "docs: add codex kickoff prompt"
```


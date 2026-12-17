# Data Engineering Interview V2 — Appointment Pipeline

[Version française](README.fr.md)

**Duration: 60 minutes · Python script or notebook · All data is fictional**

Build a reproducible pipeline that reconciles appointment bookings with later updates, enriches them with reference data, and writes a clean Parquet dataset. We assess your reasoning and implementation, not just whether the tests pass.

## Before the interview

You may clone this repository, install dependencies, inspect the source formats, and read the brief and tests. Implement the pipeline during the interview. Disable AI assistants, including Copilot and ChatGPT. You may consult library documentation.

Use Python **3.10 or later** in a dedicated environment:

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

For a notebook, install `requirements-notebook.txt`, run `python -m jupyterlab`, and select the environment's Python kernel. `main.ipynb` is an optional starter. Restart the kernel and **Run All** before presenting your result.

## Sources

The files are bundled in `data/`; no cloud credentials or downloads are needed. Inspect their **separators, encodings and data types**. Reference files may contain duplicate rows and surrounding whitespace.

| File | Role | Columns |
|---|---|---|
| `appointments.csv` | Initial booking records | `appointment_id`, `practitioner_id`, `clinic_id`, `starts_at`, `duration_minutes`, `status`, `updated_at` |
| `appointment_updates.jsonl` | Later records; one JSON object per line | Same appointment columns |
| `practitioners.parquet` | Practitioner reference | `practitioner_id`, `specialty` |
| `clinics.txt` | Clinic reference | `clinic_id`, `clinic_name`, `city` |

Each update is a **complete replacement record**, not a partial patch. Updates can introduce an appointment absent from the CSV. Neither file is sorted by update time. An appointment can have several records across both files.

## Required rules

1. **Normalize:** trim surrounding whitespace from text fields and lowercase statuses. IDs are strings: preserve leading zeroes; never convert IDs to numbers. Normalize and deduplicate the reference rows. After normalization, repeated reference keys have identical attributes; there are no conflicting reference records in this dataset.
2. **Identify usable records:** a blank/missing `appointment_id` or an unparseable `updated_at` makes that input record unusable. Exclude it before comparing versions. It cannot replace a usable older record. Count a row failing both checks only once.
3. **Choose the latest state:** combine both appointment sources and retain the record with the greatest `updated_at` **UTC instant** for each appointment. Input order is irrelevant. Equal-timestamp duplicates have identical normalized contents, so either duplicate may be retained.
4. **Validate that latest state:** retain only `scheduled` or `completed` appointments with a parseable `starts_at`, a finite positive whole-number duration, and practitioner/clinic IDs present in the references. Exclude `cancelled`, unknown statuses and other invalid latest states. **Do not fall back to an older valid version.** A cancelled booking may be included if a newer record restores it to `scheduled` or `completed`.
5. **Dates and duration:** parse timestamps to timezone-aware UTC. Naive timestamps, if encountered, mean UTC. A numeric duration such as `30` or `30.0` means 30 minutes; blanks, non-numeric values, fractions, zero, negative numbers and infinity are invalid. Durations in these inputs are small enough to fit a signed 64-bit integer.
6. **Enrich and save:** join specialty and clinic information without multiplying rows. Write one row per retained appointment, sorted by `appointment_id`. Running the pipeline again must replace its outputs rather than append records.

## Deliverables

Implement `run_pipeline()` in `main.py`, adding functions/modules as useful, or implement an equivalent notebook pipeline. Do not edit the supplied datasets or tests.

### `results/final.parquet`

Use exactly these columns, in this order, with **no null or empty-string values**:

| Columns | Required type |
|---|---|
| `appointment_id`, `practitioner_id`, `clinic_id` | String, retaining leading zeroes |
| `specialty`, `clinic_name`, `city` | String |
| `starts_at_utc` | Timezone-aware UTC datetime |
| `duration_minutes` | Integer |
| `status` | String: `scheduled` or `completed` |
| `updated_at_utc` | Timezone-aware UTC datetime |

String storage may use pandas object, pandas string or Arrow string types. UTC datetime precision may be microseconds or nanoseconds. `config.py` lists the paths and column order.

### `results/summary.json`

Write a JSON object containing exactly these six non-negative integer counts:

| Key | Definition |
|---|---|
| `input_rows` | All appointment rows read from CSV plus JSONL, including duplicates |
| `unusable_update_rows` | Input rows excluded under rule 2 |
| `superseded_rows` | Usable input rows removed when keeping one latest record per appointment, including duplicate copies |
| `latest_appointments` | Unique appointments after rule 3, before rule 4 |
| `excluded_appointments` | Latest appointments excluded under rule 4; count each appointment once |
| `output_rows` | Rows in the final dataset |

The counts must reconcile:

```text
input_rows = unusable_update_rows + superseded_rows + latest_appointments
latest_appointments = excluded_appointments + output_rows
```

## Run and check

```bash
python main.py
python -m pytest -q
# Equivalent shortcuts: make run; make test
```

The starter deliberately contains no solution. `python main.py` asks you to implement it, and output tests fail until the deliverables exist. Tests inspect the output files, so they also work with notebook solutions. For a different output location, use `python -m pytest -q tests --output-dir /path/to/results`.

At the end, run your pipeline, show the checks, and explain how you chose the latest state, handled invalid records and avoided duplicate joins. Additional tests are welcome. No dashboard, Docker image or cloud deployment is required.

Suggested pacing: 10 minutes understanding the inputs, 35 implementing, 10 checking, and 5 explaining. Partial solutions can earn credit when their reasoning is clear.

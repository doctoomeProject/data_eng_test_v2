"""Paths and output contract. Pipeline implementation belongs in main.py/notebook."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / 'data'
OUTPUT_DIR = ROOT / 'results'
SOURCES = {
    'appointments': DATA_DIR / 'appointments.csv',
    'updates': DATA_DIR / 'appointment_updates.jsonl',
    'practitioners': DATA_DIR / 'practitioners.parquet',
    'clinics': DATA_DIR / 'clinics.txt',
}
APPOINTMENT_COLUMNS = [
    'appointment_id', 'practitioner_id', 'clinic_id', 'starts_at',
    'duration_minutes', 'status', 'updated_at',
]
FINAL_COLUMNS = [
    'appointment_id', 'practitioner_id', 'clinic_id', 'specialty',
    'clinic_name', 'city', 'starts_at_utc', 'duration_minutes',
    'status', 'updated_at_utc',
]
SUMMARY_KEYS = [
    'input_rows', 'unusable_update_rows', 'superseded_rows',
    'latest_appointments', 'excluded_appointments', 'output_rows',
]

"""Checks for the supplied fixed dataset. Implement the pipeline before running."""
import json
import pandas as pd
import pytest
from pandas.api.types import is_integer_dtype, is_bool_dtype, is_datetime64_any_dtype
from config import FINAL_COLUMNS, SUMMARY_KEYS


@pytest.fixture(scope='module')
def result(output_dir):
    path=output_dir/'final.parquet'
    if not path.is_file():
        pytest.fail('Missing final.parquet: implement and run main.py or the notebook first.',pytrace=False)
    return pd.read_parquet(path)


def test_schema_and_completeness(result):
    assert list(result.columns)==FINAL_COLUMNS
    assert len(result)==17
    assert not result.isna().any().any(), 'No final column may contain nulls.'
    for column in ['appointment_id','practitioner_id','clinic_id','specialty','clinic_name','city','status']:
        assert result[column].map(lambda v:isinstance(v,str) and bool(v) and v==v.strip()).all(),column


def test_identifiers_and_order(result):
    assert result.appointment_id.is_unique
    assert result.appointment_id.tolist()==sorted(result.appointment_id)
    assert result.appointment_id.str.fullmatch(r'\d{4}').all()
    assert result.practitioner_id.str.fullmatch(r'\d{3}').all()
    assert result.clinic_id.str.fullmatch(r'\d{3}').all()


def test_types_and_allowed_values(result):
    for column in ['starts_at_utc','updated_at_utc']:
        assert is_datetime64_any_dtype(result[column].dtype),column
        assert str(result[column].dt.tz)=='UTC',column
    assert is_integer_dtype(result.duration_minutes.dtype)
    assert not is_bool_dtype(result.duration_minutes.dtype)
    assert (result.duration_minutes>0).all()
    assert result.status.isin(['scheduled','completed']).all()


@pytest.mark.parametrize('identifier',['0003','0005','0006','0007','0008','0009','0014','0015','0023','0024','0025','0026','0027','0028'])
def test_excluded_latest_states_are_not_restored(result,identifier):
    assert identifier not in set(result.appointment_id)


def test_rescheduled_appointment(result):
    row=result.set_index('appointment_id').loc['0002']
    assert row.starts_at_utc==pd.Timestamp('2027-01-12T09:30:00Z')
    assert row.duration_minutes==45
    assert row.clinic_id=='003'


def test_updated_state_uses_timestamp_not_file_order(result):
    row=result.set_index('appointment_id').loc['0012']
    assert row.status=='completed'
    assert row.starts_at_utc==pd.Timestamp('2027-01-13T13:00:00Z')
    assert row.updated_at_utc==pd.Timestamp('2026-12-03T08:00:00Z')
    assert result.set_index('appointment_id').loc['0011','status']=='scheduled'


def test_offsets_and_invalid_update_timestamps(result):
    indexed=result.set_index('appointment_id')
    assert indexed.loc['0013','updated_at_utc']==pd.Timestamp('2026-12-01T08:00:00Z')
    assert indexed.loc['0017','status']=='scheduled'
    assert indexed.loc['0020','starts_at_utc']==pd.Timestamp('2027-01-11T14:15:00Z')
    assert '0016' not in indexed.index


def test_reference_join(result):
    row=result.set_index('appointment_id').loc['0002']
    assert row.specialty=='Cardiology'
    assert row.clinic_name=='Centre de l’Érable'
    assert row.city=='Nantes'


def test_summary(output_dir,result):
    path=output_dir/'summary.json'
    assert path.is_file(), 'Write the six reconciliation counts to summary.json.'
    summary=json.loads(path.read_text(encoding='utf-8'))
    assert set(summary)==set(SUMMARY_KEYS)
    assert all(type(v) is int and v>=0 for v in summary.values())
    assert summary==dict(input_rows=51,unusable_update_rows=4,superseded_rows=16,
                        latest_appointments=31,excluded_appointments=14,output_rows=17)
    assert summary['output_rows']==len(result)

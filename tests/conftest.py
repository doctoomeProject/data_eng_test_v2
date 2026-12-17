from pathlib import Path
import pytest


def pytest_addoption(parser):
    parser.addoption('--output-dir', default=None, help='Directory containing final.parquet and summary.json')


@pytest.fixture(scope='session')
def output_dir(request):
    value=request.config.getoption('--output-dir')
    return Path(value).resolve() if value else Path(__file__).resolve().parents[1]/'results'

"""Candidate entry point. Implement the pipeline described in the README."""
from pathlib import Path
from config import DATA_DIR, OUTPUT_DIR


def run_pipeline(data_dir: Path = DATA_DIR, output_dir: Path = OUTPUT_DIR) -> None:
    """Read the four sources and write final.parquet and summary.json.

    You may add functions, modules and tests. A notebook solution is also accepted.
    """
    raise NotImplementedError('Implement run_pipeline() using the rules in README.md or README.fr.md.')


if __name__ == '__main__':
    try:
        run_pipeline()
    except NotImplementedError as error:
        raise SystemExit(str(error)) from None

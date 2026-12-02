"""Guard the public demo against accidental non-fixture data publication."""
import pytest
from commerce_pipeline.generate_sample_data import generate, write_csv
from commerce_pipeline.export_demo import require_synthetic_fixture

def test_canonical_fixture_is_accepted(tmp_path):
    write_csv(generate(), tmp_path)
    require_synthetic_fixture(tmp_path)

def test_modified_fixture_is_rejected(tmp_path):
    write_csv(generate(), tmp_path)
    path = tmp_path / 'customers.csv'
    path.write_bytes(path.read_bytes() + b'999,2026-01-01,Unexpected\r\n')
    with pytest.raises(ValueError, match='canonical synthetic fixture'):
        require_synthetic_fixture(tmp_path)

def test_missing_fixture_is_rejected(tmp_path):
    with pytest.raises(ValueError, match='canonical synthetic fixture'):
        require_synthetic_fixture(tmp_path)

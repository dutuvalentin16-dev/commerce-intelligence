from datetime import date
import pytest
from commerce_pipeline.ecb_reference import parse_csv
HEADER="CURRENCY,CURRENCY_DENOM,TIME_PERIOD,OBS_VALUE\n"
DAY=date(2026,1,2)
def test_valid_reference_observation():
    assert parse_csv(HEADER+"RON,EUR,2026-01-02,5.01\n",DAY,DAY)==[{"date":"2026-01-02","ron_per_eur":"5.01"}]
@pytest.mark.parametrize("row",["USD,EUR,2026-01-02,5","RON,EUR,2026-01-02,NaN","RON,EUR,2026-01-03,5","RON,EUR,2026-01-02,0"])
def test_invalid_reference_is_rejected(row):
    with pytest.raises(ValueError):
        parse_csv(HEADER+row+"\n",DAY,DAY)

import pytest

from app.ml.model import ml_model


@pytest.mark.parametrize("reading", [(9, 55, 42, 18), (2.5, 95, 42, 18), (2.5, 55, 85, 18), (2.5, 55, 42, 80)])
def test_single_sensor_over_limit_is_danger(client, reading):
    assert ml_model.predict(*reading)["failure_probability"] >= 0.7

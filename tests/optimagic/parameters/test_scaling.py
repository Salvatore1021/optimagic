from dataclasses import replace

import pytest

from optimagic.exceptions import InvalidScalingError
from optimagic.parameters.scaling import (
    ScalingOptions,
    pre_process_scaling,
)


def test_pre_process_scaling_trivial_case():
    scaling = ScalingOptions(
        method="start_values",
        clipping_value=1,
        magnitude=2,
    )
    got = pre_process_scaling(scaling=scaling)
    assert got == scaling


def test_pre_process_scaling_none_case():
    assert pre_process_scaling(scaling=None) is None


def test_pre_process_scaling_false_case():
    assert pre_process_scaling(scaling=False) is None


def test_pre_process_scaling_true_case():
    got = pre_process_scaling(scaling=True)
    assert got == ScalingOptions()


def test_pre_process_scaling_dict_case():
    got = pre_process_scaling(
        scaling={"method": "start_values", "clipping_value": 1, "magnitude": 2}
    )
    assert got == ScalingOptions(method="start_values", clipping_value=1, magnitude=2)


def test_pre_process_scaling_invalid_type():
    with pytest.raises(InvalidScalingError, match="Invalid scaling options"):
        pre_process_scaling(scaling="invalid")  # ty:ignore[invalid-argument-type]


def test_pre_process_scaling_invalid_dict_key():
    with pytest.raises(InvalidScalingError, match="wrong_key"):
        pre_process_scaling(scaling={"wrong_key": "start_values"})  # ty:ignore[invalid-argument-type, invalid-key]


def test_pre_process_scaling_invalid_dict_value():
    with pytest.raises(InvalidScalingError, match="clipping_value"):
        pre_process_scaling(scaling={"clipping_value": "invalid"})  # ty:ignore[invalid-argument-type]


def test_scaling_options_invalid_method_value():
    with pytest.raises(InvalidScalingError, match="method"):
        ScalingOptions(method="invalid")  # ty:ignore[invalid-argument-type]


def test_scaling_options_invalid_clipping_value_type():
    with pytest.raises(InvalidScalingError, match="clipping_value"):
        ScalingOptions(clipping_value="invalid")  # ty:ignore[invalid-argument-type]


def test_scaling_options_invalid_magnitude_value_type():
    with pytest.raises(InvalidScalingError, match="magnitude"):
        ScalingOptions(magnitude="invalid")  # ty:ignore[invalid-argument-type]


@pytest.mark.parametrize("value", [-1, 0, float("nan")])
def test_scaling_options_invalid_magnitude_value_range(value):
    with pytest.raises(InvalidScalingError, match="magnitude"):
        ScalingOptions(magnitude=value)


@pytest.mark.parametrize("value", [-1, 0, float("nan")])
def test_scaling_options_invalid_clipping_value_range(value):
    with pytest.raises(InvalidScalingError, match="clipping_value"):
        ScalingOptions(clipping_value=value)


def test_scaling_options_reports_all_invalid_options():
    with pytest.raises(InvalidScalingError) as excinfo:
        ScalingOptions(method="invalid", clipping_value=-1, magnitude="invalid")  # ty:ignore[invalid-argument-type]
    msg = str(excinfo.value)
    assert "method" in msg
    assert "clipping_value" in msg
    assert "magnitude" in msg


def test_scaling_options_str_option_is_converted():
    scaling = ScalingOptions(clipping_value="0.5", magnitude="2")  # ty:ignore[invalid-argument-type]
    assert isinstance(scaling.clipping_value, float)
    assert scaling.clipping_value == 0.5
    assert isinstance(scaling.magnitude, float)
    assert scaling.magnitude == 2.0


def test_scaling_options_validation_works_in_replace():
    with pytest.raises(InvalidScalingError, match="magnitude"):
        replace(ScalingOptions(), magnitude=-1)

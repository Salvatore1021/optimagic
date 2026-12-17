from dataclasses import dataclass
from typing import Literal, TypedDict

import pydantic
from typing_extensions import NotRequired

from optimagic.exceptions import InvalidScalingError
from optimagic.typing import DEFAULT_PYDANTIC_CONFIG, PositiveFloat, validated_dataclass


def _scaling_options_error(e: pydantic.ValidationError) -> Exception:
    msg = f"The following scaling options are invalid:\n\n{e}"
    return InvalidScalingError(msg)


@validated_dataclass(config=DEFAULT_PYDANTIC_CONFIG, make_error=_scaling_options_error)
@dataclass(frozen=True)
class ScalingOptions:
    """Scaling options in optimization problems.

    Raises:
        InvalidScalingError: If scaling options cannot be processed, e.g. because they
            do not have the correct type.

    """

    method: Literal["start_values", "bounds"] = "start_values"
    """The method used for scaling. Can be "start_values" or "bounds". Default is
    "start_values"."""

    clipping_value: PositiveFloat = 0.1
    """The minimum value to which elements are clipped to avoid division by zero. Must
    be a positive number. Default is 0.1."""

    magnitude: PositiveFloat = 1.0
    """A factor by which the scaled parameters are multiplied to adjust their magnitude.
    Must be a positive number. Default is 1.0."""


class ScalingOptionsDict(TypedDict):
    method: NotRequired[Literal["start_values", "bounds"]]
    clipping_value: NotRequired[float]
    magnitude: NotRequired[float]


def pre_process_scaling(
    scaling: bool | ScalingOptions | ScalingOptionsDict | None,
) -> ScalingOptions | None:
    """Convert all valid types of scaling options to optimagic.ScalingOptions.

    This just harmonizes multiple ways of specifying scaling options into a single
    format. It performs runtime type checks, but it does not check whether scaling
    options are consistent with other option choices.

    Args:
        scaling: The user provided scaling options.

    Returns:
        The scaling options in the optimagic format.

    Raises:
        InvalidScalingError: If scaling options cannot be processed, e.g. because they
            do not have the correct type.

    """
    if isinstance(scaling, bool):
        scaling = ScalingOptions() if scaling else None
    elif isinstance(scaling, ScalingOptions) or scaling is None:
        pass
    else:
        try:
            scaling = ScalingOptions(**scaling)
        except (KeyboardInterrupt, SystemExit):
            raise
        except Exception as e:
            if isinstance(e, InvalidScalingError):
                raise e
            raise InvalidScalingError(
                f"Invalid scaling options of type: {type(scaling)}. Scaling options "
                "must be of type optimagic.ScalingOptions, a dictionary with a subset "
                "of the keys {'method', 'clipping_value', 'magnitude'}, None, or a "
                "boolean."
            ) from e

    return scaling

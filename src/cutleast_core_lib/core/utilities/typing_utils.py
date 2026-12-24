"""
Copyright (c) Cutleast
"""

from abc import ABC, abstractmethod
from typing import (
    TYPE_CHECKING,
    Literal,
    Optional,
    Protocol,
    Self,
    TypeAlias,
    TypeVar,
    cast,
    get_origin,
    overload,
)

_T = TypeVar("_T")


if TYPE_CHECKING:
    AbstractBase: TypeAlias = ABC
else:

    class AbstractBase:
        """
        Provides a metaclass-neutral base for statically abstract classes.
        """


def checked_cast(type_hint: type[_T], value: object) -> _T:
    """
    Similar to `typing.cast` but checks the type of the specified value and raises a
    `TypeError` if the value does not conform the specified type.

    For generic types, this only checks the origin's type. For example, for `list[str]`,
    it is only checked, if the value is of type `list`. The subtype is neither
    inspectable nor checkable during runtime.

    Args:
        type_hint (type[_T]): Type to cast to.
        value (object): Value to cast.

    Raises:
        TypeError: If the value cannot be cast to the type.

    Returns:
        _T: The cast value.
    """

    if not isinstance(value, get_origin(type_hint) or type_hint):
        raise TypeError(
            f"Cannot cast value of type '{type(value).__name__}'"
            f" to '{type_hint.__name__}': {value!r}"
        )

    return cast(_T, value)


def not_none(value: Optional[_T]) -> _T:
    """
    Checks if the specified value is not `None` and raises a `ValueError` if it is.

    Args:
        value (Optional[_T]): Value to check.

    Raises:
        ValueError: If the value is `None`.

    Returns:
        _T: The value if it is not `None`.
    """

    if value is None:
        raise ValueError("Value cannot be None")

    return value


@overload
def coalesce(*values: Optional[_T], optional: Literal[False] = False) -> _T: ...


@overload
def coalesce(*values: Optional[_T], optional: Literal[True]) -> Optional[_T]: ...


@overload
def coalesce(*values: Optional[_T], optional: bool) -> Optional[_T]: ...


def coalesce(*values: Optional[_T], optional: bool = False) -> Optional[_T]:
    """
    Returns the first non-`None` value from the specified values.

    Args:
        *values (Optional[_T]): Values to check.
        optional (bool, optional):
            Whether to return `None` instead of raising an exception if all values are
            `None`. Defaults to False.

    Raises:
        ValueError: If all values are `None` and `optional` is False.

    Returns:
        Optional[_T]:
            The first non-`None` value, or `None` if no value was found and `optional`
            is True.
    """

    for value in values:
        if value is not None:
            return value

    if optional:
        return None

    raise ValueError("All values are None")


class Comparable(Protocol):
    """Protocol for annotating comparable types."""

    @abstractmethod
    def __lt__(self, other: Self, /) -> bool:
        pass

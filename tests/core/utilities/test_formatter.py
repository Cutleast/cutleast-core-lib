"""
Copyright (c) Cutleast
"""

from datetime import UTC, datetime, timedelta

import pytest
from pytest_mock import MockerFixture

from cutleast_core_lib.core.utilities.formatter import Formatter


class TestFormatter:
    """
    Tests `core.utilities.formatter.Formatter`.
    """

    NOW: datetime = datetime(2026, 7, 1, 12, tzinfo=UTC)
    """The time that relative times are compared with."""

    @pytest.mark.parametrize(
        "elapsed, expected",
        [
            (timedelta(seconds=-59), "just now"),
            (timedelta(0), "just now"),
            (timedelta(seconds=59), "just now"),
            (timedelta(minutes=1), "1 minute ago"),
            (timedelta(minutes=59, seconds=59), "59 minutes ago"),
            (timedelta(hours=1), "1 hour ago"),
            (timedelta(hours=23, minutes=59), "23 hours ago"),
            (timedelta(days=1), "1 day ago"),
            (timedelta(days=29), "29 days ago"),
            (timedelta(days=30), "1 month ago"),
            (timedelta(days=364), "11 months ago"),
            (timedelta(days=365), "1 year ago"),
            (timedelta(days=800), "2 years ago"),
        ],
    )
    def test_format_relative_time(self, elapsed: timedelta, expected: str) -> None:
        """
        Tests that the largest fitting unit is used.

        Args:
            elapsed (timedelta): The time since the timestamp.
            expected (str): The expected text.
        """

        # when
        text: str = Formatter.format_relative_time(
            TestFormatter.NOW - elapsed, TestFormatter.NOW
        )

        # then
        assert text == expected

    def test_format_relative_time_in_future(self) -> None:
        """
        Tests that the full timestamp is used for times in the future.
        """

        # given
        timestamp: datetime = TestFormatter.NOW + timedelta(hours=1)

        # when
        text: str = Formatter.format_relative_time(timestamp, TestFormatter.NOW)

        # then
        assert text == Formatter.format_timestamp(timestamp)

    def test_format_timestamp(self) -> None:
        """
        Tests the formats with a timestamp in local time.
        """

        # given
        timestamp = datetime(2026, 7, 1, 9, 5, 3)

        # then
        assert Formatter.format_timestamp(timestamp) == "2026-07-01 09:05:03"
        assert Formatter.format_timestamp(timestamp, short=True) == "26-07-01 09:05"
        assert Formatter.format_time(timestamp) == "09:05"

    @pytest.mark.parametrize(
        "value, precision, expected",
        [
            (1234567, 2, "1,234,567"),
            (1234.567, 2, "1,234.57"),
            (1234.567, 0, "1,235"),
            (1234.567, -1, "1,234.567"),
        ],
    )
    def test_format_number(self, value: float, precision: int, expected: str) -> None:
        """
        Tests the separators and the number of digits.

        Args:
            value (float): The number.
            precision (int): The number of digits after the decimal separator.
            expected (str): The expected text.
        """

        # then
        assert Formatter.format_number(value, precision) == expected

    def test_format_distance(self) -> None:
        """
        Tests that long distances are formatted in kilometers.
        """

        # then
        assert Formatter.format_distance(999.5) == "999.50 m"
        assert Formatter.format_distance(1500) == "1.50 km"

    def test_scale_value_simple(self) -> None:
        """
        Tests `core.utilities.formatter.Formatter.scale_value()` on a simple value.
        """

        # given
        input_value: float = 1234567.89
        expected_output: str = "1.18 MB"

        # when
        real_output: str = Formatter.scale_value(input_value)

        # then
        assert expected_output == real_output

    def test_scale_value_negative(self) -> None:
        """
        Tests `core.utilities.formatter.Formatter.scale_value()` on a negative value.
        """

        # given
        input_value: float = -1234567.89
        expected_output: str = "-1.18 MB"

        # when
        real_output: str = Formatter.scale_value(input_value)

        # then
        assert expected_output == real_output

    def test_scale_value_small(self) -> None:
        """
        Tests `core.utilities.formatter.Formatter.scale_value()` on a value smaller than
        the factor.
        """

        # given
        input_value: float = 123.00
        expected_output: str = "123 B"

        # when
        real_output: str = Formatter.scale_value(input_value)

        # then
        assert expected_output == real_output

    def test_scale_value_localized(self, mocker: MockerFixture) -> None:
        """
        Tests `core.utilities.formatter.Formatter.scale_value()` with the decimal
        separator of another locale.

        Args:
            mocker (MockerFixture): The mocker fixture.
        """

        # given
        mocker.patch.object(Formatter, "get_decimal_separator", return_value=",")

        # then
        assert Formatter.scale_value(1234567.89) == "1,18 MB"
        assert Formatter.scale_value(123) == "123 B"

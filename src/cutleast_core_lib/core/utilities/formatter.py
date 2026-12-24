"""
Copyright (c) Cutleast
"""

from datetime import datetime, timedelta
from typing import Optional

from PySide6.QtWidgets import QApplication


class Formatter:
    """
    Helper class for formatting values for display in the UI.
    """

    @staticmethod
    def get_decimal_separator() -> str:
        """
        Get the decimal separator character for the current locale.

        Returns:
            str: The decimal separator character.
        """

        return QApplication.translate("Formatter", "[decimal_point].").removeprefix(
            "[decimal_point]"
        )

    @staticmethod
    def get_thousands_separator() -> str:
        """
        Get the thousands separator character for the current locale.

        Returns:
            str: The thousands separator character.
        """

        return QApplication.translate("Formatter", "[thousands_sep],").removeprefix(
            "[thousands_sep]"
        )

    @staticmethod
    def get_timestamp_format() -> str:
        """
        Get the timestamp format string for the current locale.

        Returns:
            str: The timestamp format string.
        """

        return QApplication.translate(
            "Formatter", "[timestamp_format]%Y-%m-%d %H:%M:%S"
        ).removeprefix("[timestamp_format]")

    @staticmethod
    def get_short_timestamp_format() -> str:
        """
        Get the short timestamp format string for the current locale.

        Returns:
            str: The timestamp format string.
        """

        return QApplication.translate(
            "Formatter", "[short_timestamp_format]%y-%m-%d %H:%M"
        ).removeprefix("[short_timestamp_format]")

    @staticmethod
    def format_timestamp(timestamp: datetime, short: bool = False) -> str:
        """
        Format a timestamp for display in the UI, using the locale-specific format.

        Args:
            timestamp (datetime): The timestamp to format.
            short (bool, optional):
                If to use a short format for the timestamp. Defaults to False.

        Returns:
            str: The formatted timestamp string.
        """

        timestamp_format: str = (
            Formatter.get_short_timestamp_format()
            if short
            else Formatter.get_timestamp_format()
        )
        return timestamp.astimezone().strftime(timestamp_format)

    @staticmethod
    def get_time_format() -> str:
        """
        Returns:
            str: The time format string.
        """

        return QApplication.translate("Formatter", "[time_format]%H:%M").removeprefix(
            "[time_format]"
        )

    @staticmethod
    def format_time(timestamp: datetime) -> str:
        """
        Formats the time part of a timestamp for display in the UI, using the
        locale-specific format.

        Args:
            timestamp (datetime): The timestamp to format.

        Returns:
            str: The formatted time of the timestamp.
        """

        return timestamp.astimezone().strftime(Formatter.get_time_format())

    @staticmethod
    def format_relative_time(timestamp: datetime, now: Optional[datetime] = None) -> str:
        """
        Formats how long ago a timestamp was in its largest unit, for example
        "3 days ago". The text is not updated by itself as time passes.

        Args:
            timestamp (datetime): The timestamp to format.
            now (Optional[datetime], optional):
                The time to compare with. Defaults to None (the current time).

        Returns:
            str:
                The localized relative time or the full timestamp if it is in the future.
        """

        elapsed: timedelta = (
            now or datetime.now()
        ).astimezone() - timestamp.astimezone()
        minutes: int = int(elapsed.total_seconds() / 60)

        if minutes < 0:
            return Formatter.format_timestamp(timestamp)

        if minutes < 1:
            return QApplication.translate("Formatter", "just now")

        if minutes < 60:
            return (
                QApplication.translate("Formatter", "1 minute ago")
                if minutes == 1
                else QApplication.translate("Formatter", "{0} minutes ago").format(
                    minutes
                )
            )

        hours: int = minutes // 60
        if hours < 24:
            return (
                QApplication.translate("Formatter", "1 hour ago")
                if hours == 1
                else QApplication.translate("Formatter", "{0} hours ago").format(hours)
            )

        return Formatter.__format_elapsed_days(elapsed.days)

    @staticmethod
    def __format_elapsed_days(days: int) -> str:
        """
        Args:
            days (int): The number of days since a timestamp.

        Returns:
            str: The localized relative time in days, months or years.
        """

        if days < 30:
            return (
                QApplication.translate("Formatter", "1 day ago")
                if days == 1
                else QApplication.translate("Formatter", "{0} days ago").format(days)
            )

        if days < 365:
            # Twelve months of 30 days are shorter than a year.
            months: int = min(days // 30, 11)
            return (
                QApplication.translate("Formatter", "1 month ago")
                if months == 1
                else QApplication.translate("Formatter", "{0} months ago").format(months)
            )

        years: int = days // 365
        return (
            QApplication.translate("Formatter", "1 year ago")
            if years == 1
            else QApplication.translate("Formatter", "{0} years ago").format(years)
        )

    @staticmethod
    def format_number(value: float, precision: int = 2) -> str:
        """
        Formats a number with the locale-specific thousands and decimal separator.

        Args:
            value (float): Number to format.
            precision (int, optional): Number of digits after the decimal separator.

        Returns:
            str: Formatted number.
        """

        decimal_sep: str = Formatter.get_decimal_separator()
        thousands_sep: str = Formatter.get_thousands_separator()

        # Format the number with the appropriate separators
        if isinstance(value, int):
            return f"{value:,}".replace(",", thousands_sep)
        elif precision > 0:
            # For floats, we want to ensure that the decimal separator is correct
            return (
                f"{value:,.{precision}f}".replace(",", "TEMP")
                .replace(".", decimal_sep)
                .replace("TEMP", thousands_sep)
            )
        elif precision == 0:
            return (
                f"{round(value):,}".replace(",", "TEMP")
                .replace(".", decimal_sep)
                .replace("TEMP", thousands_sep)
            )
        else:
            return (
                f"{value:,}".replace(",", "TEMP")
                .replace(".", decimal_sep)
                .replace("TEMP", thousands_sep)
            )

    @staticmethod
    def format_distance(value: float) -> str:
        """
        Formats a distance in meters with the locale-specific decimal separator and a
        fitting "m" or "km" suffix.

        Args:
            value (float): Distance in meters to format.

        Returns:
            str: Formatted distance.
        """

        if value < 1_000:
            return f"{Formatter.format_number(value)} m"

        return f"{Formatter.format_number(value / 1_000)} km"

    @staticmethod
    def scale_value(value: float, unit: str = "B", factor: int = 1024) -> str:
        """
        Scales a value to its proper format with a unit and a factor as
        scaling and returns it as string with the locale-specific decimal separator;
        for e.g:

            1253656 => '1.20 MB'

            1253656678 => '1.17 GB'

        Args:
            value (float): Value to scale.
            unit (str, optional): Unit suffix. Defaults to "B" (Bytes).
            factor (int, optional): Scaling factor. Defaults to 1024 (Bytes).

        Returns:
            str: Scaled value with unit and scale suffix.
        """

        decimal_sep: str = Formatter.get_decimal_separator()

        for suffix in ["", "K", "M", "G", "T", "P", "H"]:
            if abs(value) < factor:
                if f"{value:.2f}".split(".")[1] == "00":
                    return f"{int(value)} {suffix}{unit}"

                return f"{value:.2f}".replace(".", decimal_sep) + f" {suffix}{unit}"

            value /= factor

        return str(value).replace(".", decimal_sep)

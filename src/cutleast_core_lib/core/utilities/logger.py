"""
Copyright (c) Cutleast
"""

import faulthandler
import logging
import os
import re
import sys
import time
from collections.abc import Callable
from datetime import datetime
from functools import wraps
from io import TextIOWrapper
from pathlib import Path
from typing import Any, Optional, ParamSpec, TextIO, TypeVar, override

from .base_enum import BaseEnum
from .datetime import datetime_format_to_regex
from .singleton import Singleton

P = ParamSpec("P")
R = TypeVar("R")


class Logger(logging.Logger, Singleton):
    """
    Singleton class for application logging. Copies all logging messages from
    `sys.stdout` and `sys.stderr` to a file and executes a callback with the new message.
    """

    __lines: list[str]
    __root_logger: logging.Logger
    __log_handler: logging.StreamHandler

    __stdout: Optional[TextIO] = None
    __stderr: Optional[TextIO] = None

    __log_file_path: Path
    __log_file: TextIOWrapper

    __callback: Callable[[str], None] | None = None

    class Level(BaseEnum):
        """Enum for logging levels."""

        Debug = "DEBUG"
        """Debugging log level"""

        Info = "INFO"
        """Information log level"""

        Warning = "WARNING"
        """Warning log level"""

        Error = "ERROR"
        """Error log level"""

        Critical = "CRITICAL"
        """Critical log level"""

    def __init__(
        self, log_file: Path, fmt: Optional[str] = None, date_fmt: Optional[str] = None
    ) -> None:
        """
        Args:
            log_file (Path): Path to log file.
            fmt (Optional[str], optional): Logging format. Defaults to None.
            date_fmt (Optional[str], optional): Date format. Defaults to None.
        """

        logging.Logger.__init__(self, "Logger")
        Singleton.__init__(self)

        # Create log folder if it doesn't exist
        os.makedirs(log_file.parent, exist_ok=True)

        self.__log_file_path = log_file
        self.__log_file = log_file.open("a", encoding="utf8")

        # Native crashes (e.g. access violations in Qt) bypass Python's exception
        # handling and would otherwise leave no trace in the log. The file must stay
        # open as long as the fault handler is enabled, as it only keeps its descriptor.
        faulthandler.enable(file=self.__log_file)

        self.__root_logger = logging.getLogger()
        formatter = logging.Formatter(fmt, date_fmt)
        self.__log_handler = logging.StreamHandler(self)
        self.__log_handler.setFormatter(formatter)
        self.__root_logger.addHandler(self.__log_handler)
        self.addHandler(self.__log_handler)
        self.__lines = []

        self.open()

    def open(self) -> None:  # noqa: D102
        self.__stdout = sys.stdout
        self.__stderr = sys.stderr

        sys.stdout = self
        sys.stderr = self

    @override
    def setLevel(self, level: Level) -> None:  # type: ignore
        """
        Sets logging level.

        Args:
            level (Level): New logging level.
        """

        self.__root_logger.setLevel(level.value)
        self.__log_handler.setLevel(level.value)

        super().setLevel(level.value)

    def set_callback(self, callback: Callable[[str], None] | None) -> None:
        """
        Sets callback that is called everytime something is written stdout.

        Args:
            callback (Callable[[str], None] | None):
                A method or function taking a string as argument.
                Existing callback is removed if None.
        """

        self.__callback = callback

    @staticmethod
    def clean_log_folder(folder: Path, basename: str, num_of_files: int) -> None:
        """
        Deletes old log files from log folder matching until there is
        a specified number of files left.

        Args:
            folder (Path): Path to log folder.
            basename (str): Basename of log files.
            num_of_files (int): Number of newest log files to keep.
                Keeps all log files if it is negative.
        """

        if num_of_files < 0:
            return

        log_filename_pattern: str = datetime_format_to_regex(basename)
        log_files: list[Path] = [
            file
            for file in folder.glob("*")
            if file.is_file()
            and re.match(log_filename_pattern, file.name, re.IGNORECASE)
        ]
        log_files.sort(key=lambda name: datetime.strptime(name.name, basename))

        while len(log_files) > num_of_files:
            os.remove(log_files.pop(0))

    def close(self) -> None:  # noqa: D102
        sys.stdout = self.__stdout
        sys.stderr = self.__stderr
        faulthandler.disable()
        self.__log_file.close()

    def write(self, string: str) -> None:
        """
        Writes a string to stdout and calls callback with string as argument

        Args:
            string (str): Message.
        """

        try:
            self.__lines.append(string)
            self.__log_file.write(string)
            if self.__stdout is not None:
                self.__stdout.write(string)
        except Exception as ex:  # noqa: BLE001
            if self.__stdout is not None:
                self.__stdout.write(f"Logging error occured: {ex}")

        if self.__callback is not None:
            self.__callback(string)

    def flush(self) -> None:
        """
        Flushes file.
        """

        self.__log_file.flush()

    def fileno(self) -> int:  # noqa: D102
        if self.__stdout is not None:
            return self.__stdout.fileno()

        return self.__log_file.fileno()

    def get_content(self) -> str:
        """
        Returns content of current log as string.

        Returns:
            str: Content of current log.
        """

        return "".join(self.__lines)

    def get_file_path(self) -> Path:
        """
        Returns path to current log file.

        Returns:
            Path: Path to current log file.
        """

        return self.__log_file_path

    @staticmethod
    def log_str_dict(logger: logging.Logger, string_dict: dict[str, Any]) -> None:
        """
        Prints the specified dictionary prettified and formatted to the specified logger
        with log level `Logger.Level.INFO`.

        Args:
            logger (logging.Logger): Logger to print to
            string_dict (dict[str, Any]): Dictionary to print
        """

        indent: int = max(len(key) + 1 for key in string_dict)
        for key, value in string_dict.items():
            logger.info(f"{key.rjust(indent)} = {value!r}")

    @classmethod
    def timeit(
        cls, *, logger_name: Optional[str] = None
    ) -> Callable[[Callable[P, R]], Callable[P, R]]:
        """
        Decorator that logs the execution time of a function.

        Args:
            logger_name (Optional[str], optional): Name of logger to use.
                If not specified, uses the root logger.

        Returns:
            Callable[[Callable[P, R]], Callable[P, R]]: Decorator
        """

        def decorator(func: Callable[P, R]) -> Callable[P, R]:
            @wraps(func)
            def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
                start_time: float = time.time()
                result: R = func(*args, **kwargs)
                end_time: float = time.time()
                logger: logging.Logger = logging.getLogger(logger_name)
                logger.info(
                    f"Function '{func.__qualname__}' took {end_time - start_time:.4f} "
                    "second(s) to execute."
                )
                return result

            return wrapper

        return decorator

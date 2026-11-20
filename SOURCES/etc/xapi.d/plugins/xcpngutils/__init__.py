# -*- coding: utf-8 -*-

import logging
import logging.handlers
import os
import signal
import subprocess
import sys
import traceback
import types  # noqa: F401 (used in type comments)
from contextlib import contextmanager
from functools import wraps

try:
    from typing import (  # noqa: F401
        TYPE_CHECKING,
        Any,
        Callable,
        Iterator,
        List,
        NoReturn,
        Optional,
        Type,
        Union,
    )
except ImportError:  # python 2.7 without typing module
    TYPE_CHECKING = False  # type: ignore[misc]

if TYPE_CHECKING:
    from typing_extensions import TypedDict
    RunResult = TypedDict('RunResult', {
        'stdout': str,
        'stderr': str,
        'command': List[str],
        'returncode': int,
    })

import XenAPIPlugin


class NoNewlineFormatter(logging.Formatter):
    def format(self, record):
        # type: (logging.LogRecord) -> str
        formatted = super(NoNewlineFormatter, self).format(record)
        return formatted.replace("\n", "\\n").replace("\r", "\\r")

def configure_logging(name):
    # type: (str) -> logging.Logger
    log_file = "/var/log/" + name + "-plugin.log"
    enable_dev_logging_file = "/opt/xensource/packages/files/" + name + "-plugin/devlogging_enabled"

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    def handle_unhandled_exceptions(exception_type, exception_value, exception_traceback):
        # type: (Type[BaseException], BaseException, Optional[types.TracebackType]) -> None
        if not issubclass(exception_type, KeyboardInterrupt):
            log_unhandled_exception("standalone", exception_type, exception_value,
                                    exception_traceback)
        sys.__excepthook__(exception_type, exception_value, exception_traceback)

    def log_unhandled_exception(origin, exception_type, exception_value, exception_traceback):
        # type: (str, Type[BaseException], BaseException, Optional[types.TracebackType]) -> None
        logger.error("Nobody caught %s exception: %s" % (origin, exception_type))
        problem = traceback.format_exception(exception_type,
                                             exception_value,
                                             exception_traceback)
        for line in problem:
            logger.error(line)

    formatter = NoNewlineFormatter(
        '%(asctime)s - [%(process)d] - %(levelname)s - %(message)s',
        '%Y-%m-%d %H:%M:%S')

    handlers = []  # type: List[logging.Handler]
    log_level = logging.INFO  # type: int

    if os.access(os.path.dirname(log_file), os.W_OK):
        fileh = logging.handlers.RotatingFileHandler(log_file, maxBytes=5 * 1024 * 1024, backupCount=5)
        handlers.append(fileh)

    if os.path.exists(enable_dev_logging_file) or not handlers:
        handlers.append(logging.StreamHandler(sys.stdout))
        log_level = logging.DEBUG

    # Configure and add all handlers
    for handler in handlers:
        handler.setLevel(log_level)
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    sys.excepthook = handle_unhandled_exceptions
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    return logger


class ProcessException(subprocess.CalledProcessError):
    def __init__(self, code, command, stdout, stderr):
        # type: (int, List[str], str, str) -> None
        super(ProcessException, self).__init__(code, command, output=stdout)
        self.stderr = stderr  # stderr= keyword only in py3.5+

    def __str__(self):
        # type: () -> str
        return "Command '%s' failed with code: %d" % (self.cmd, self.returncode)

def _to_native_str(data):
    # type: (str | bytes) -> str
    # py2: keep bytes (== str), as unicode breaks "{}".format() on non-ASCII output
    if isinstance(data, str):
        return data
    return data.decode('utf-8', 'replace')

def run_command(command, check=True):
    # type: (List[str], bool) -> RunResult
    with open(os.devnull, 'rb') as devnull:
        proc = subprocess.Popen(
            command,
            stdin=devnull,  # 2.7 doesn't have subprocess.DEVNULL
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            close_fds=True,  # 2.7's default is False
        )
        out, err = proc.communicate()

    result = {
        'stdout': _to_native_str(out),
        'stderr': _to_native_str(err),
        'command': command,
        'returncode': proc.returncode,
    }  # type: RunResult

    if check and proc.returncode != 0:
        raise ProcessException(proc.returncode, command, result['stdout'], result['stderr'])
    return result


class TimeoutException(Exception):
    pass

@contextmanager
def timeout(seconds):
    # type: (int) -> Iterator[None]
    def handler(signum, frame):
        # type: (int, Optional[object]) -> None
        raise TimeoutException()

    old_handler = signal.signal(signal.SIGALRM, handler)

    try:
        signal.alarm(seconds)
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old_handler)


def strtobool(str):
    # type: (Optional[str]) -> bool
    # Note: `distutils` package is deprecated and slated for removal in Python 3.12.
    # There is not alternative for strtobool.
    # See: https://peps.python.org/pep-0632/#migration-advice
    # So this is a custom implementation with differences:
    # - A boolean is returned instead of integer
    # - Empty string and None are supported (False is returned in this case)
    if not str:
        return False
    str = str.lower()
    if str in ('y', 'yes', 't', 'true', 'on', '1'):
        return True
    if str in ('n', 'no', 'f', 'false', 'off', '0'):
        return False
    raise ValueError("invalid truth value '{}'".format(str))


def raise_plugin_error(code, message, details='', backtrace=''):
    # type: (Union[str, int], str, str, str) -> NoReturn
    raise XenAPIPlugin.Failure(str(code), [message, details, backtrace])


def error_wrapped(func):
    # type: (Callable[..., Any]) -> Callable[..., Any]
    @wraps(func)
    def wrapper(*args, **kwds):
        # type: (*Any, **Any) -> Any
        try:
            return func(*args, **kwds)
        except XenAPIPlugin.Failure:
            # pass through what was already handled
            raise
        except EnvironmentError as e:
            message = e.strerror if e.strerror is not None else str(e.args)
            raise XenAPIPlugin.Failure(str(e.errno), [message, str(e.filename), traceback.format_exc()])
        except ProcessException as e:
            raise_plugin_error(
                e.returncode, str(e),
                details="stdout: '%s', stderr: '%s'" % (e.output, e.stderr), backtrace=traceback.format_exc()
            )
        except Exception as e:
            raise_plugin_error('-1', str(e), backtrace=traceback.format_exc())

    return wrapper


def install_package(package_name):
    # type: (str) -> RunResult
    return run_command(['yum', 'install', '-y', package_name])

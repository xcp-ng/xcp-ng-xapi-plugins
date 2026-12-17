import errno
import fcntl
import os
import signal
import sys
import types  # noqa: F401 (used in type comments)

try:
    from typing import IO, Any, Callable, NoReturn, Optional, Union  # noqa: F401
except ImportError:  # python 2.7 without typing module
    pass

from xcpngutils import TimeoutException, timeout

FILE_LOCKER_DIRECTORY = "/var/run/"

def safe_flock(file, flags):
    # type: (Any, int) -> None
    filename = file.name

    while True:
        try:
            fd = file.fileno()
            fcntl.flock(fd, flags)
            return
        except IOError as e:
            if e.errno == errno.EINTR:
                continue

            if e.errno != errno.EBADF and e.errno != errno.EINVAL:
                raise

            # Retry if file has been removed.
            stat = os.fstat(fd)
            if stat.st_nlink or (flags & fcntl.LOCK_UN):
                raise e

            file.close()
            file = open(filename, 'a+')

class FileLocker(object):
    __slots__ = ('pid', 'lockname', 'filename', 'previous_signal', 'file', 'timeout', 'auto_remove')

    def __init__(self, lockname=None, timeout=0, auto_remove=True, dir=None):
        # type: (Optional[str], int, bool, Optional[str]) -> None
        if not dir:
            dir = FILE_LOCKER_DIRECTORY
        if not os.path.exists(dir):
            os.makedirs(dir)

        self.pid = os.getpid()
        self.lockname = lockname
        self.filename = self._make_filename(dir)
        self.previous_signal = None  # type: Union[Callable[[int, Optional[types.FrameType]], Any], int, None]
        self.file = None  # type: Optional[IO[str]]
        self.timeout = timeout
        self.auto_remove = auto_remove

    def __del__(self):
        # type: () -> None
        self.unlock()

    def __enter__(self):
        # type: () -> FileLocker
        self.lock()
        return self

    def __exit__(self, exception_type, exception_value, traceback):
        # type: (Optional[type], Optional[BaseException], object) -> None
        self.unlock()

    def lock(self, override_timeout=None):
        # type: (Optional[int]) -> None
        cur_timeout = override_timeout if override_timeout is not None else self.timeout
        try:
            self.file = open(self.filename, 'a+')
            if cur_timeout <= 0:
                safe_flock(self.file, fcntl.LOCK_EX | fcntl.LOCK_NB)
            else:
                try:
                    with timeout(cur_timeout):
                        safe_flock(self.file, fcntl.LOCK_EX)
                except TimeoutException:
                    self._timeout_reached()
                    raise Exception('Timeout reached')
        except Exception:
            if self.file:
                self.file.close()
                self.file = None
            raise

        self._register_signal_handler()
        self._locked()

    def unlock(self):
        # type: () -> None
        file = self.file
        if not file:
            return

        self._unregister_signal_handler()

        try:
            self._unlocked()
        except Exception:
            pass

        if self.auto_remove:
            try:
                os.remove(self.filename)
            except Exception:
                pass

        try:
            safe_flock(file, fcntl.LOCK_UN)
        except IOError as error:
            if error.errno != errno.EBADF:
                raise
        finally:
            # An exception can be thrown if it exists remaining data to flush, so reset file before close.
            self.file = None
            file.close()

    def _make_filename(self, dir):
        # type: (str) -> str
        if self.lockname is not None:
            filename = self.lockname
        else:
            filename = '{}.lock'.format(os.path.basename(sys.argv[0]))
        return os.path.abspath(os.path.join(dir, filename))

    def _handle_sigterm(self, signum, frame):
        # type: (int, Optional[object]) -> NoReturn
        self.unlock()
        raise SystemExit(1)

    def _register_signal_handler(self):
        # type: () -> None
        self.previous_signal = signal.signal(signal.SIGTERM, self._handle_sigterm)

    def _unregister_signal_handler(self):
        # type: () -> None
        signal.signal(signal.SIGTERM, self.previous_signal)
        self.previous_signal = None

    def _timeout_reached(self):
        # type: () -> None
        pass

    def _locked(self):
        # type: () -> None
        pass

    def _unlocked(self):
        # type: () -> None
        pass

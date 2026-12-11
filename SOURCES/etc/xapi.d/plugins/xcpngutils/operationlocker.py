try:
    from typing import Optional  # noqa: F401
except ImportError:  # python 2.7 without typing module
    pass

from xcpngutils.filelocker import FileLocker


class OperationLocker(FileLocker):
    def lock(self, override_timeout=None):
        # type: (Optional[int]) -> None
        try:
            # noinspection PyProtectedMember
            super(OperationLocker, self).lock(override_timeout)
        except Exception:
            raise Exception('The plugin is busy.')

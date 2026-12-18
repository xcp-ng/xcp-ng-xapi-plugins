import os
import sys

import mocked_xen_api_plugin
import mocked_yum
import pytest


def pytest_configure():
    # Same name as FileLocker._make_filename: it depends on the test runner (pytest, python -m pytest, IDE).
    pytest.plugins_lock_file = '/var/lib/xcp-ng-xapi-plugins/{}.lock'.format(os.path.basename(sys.argv[0]))  # type: str

# Not installed.
sys.modules['XenAPIPlugin'] = mocked_xen_api_plugin

# Mock yum globally, module is not necessarily present on the system.
sys.modules['yum'] = mocked_yum

sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', 'SOURCES', 'etc', 'xapi.d', 'plugins'))

pytest_plugins = ("pyfakefs",)

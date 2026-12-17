import os
import sys

import mocked_xen_api_plugin
import mocked_yum
import pytest


def pytest_configure():
    pytest.plugins_lock_file = '/var/lib/xcp-ng-xapi-plugins/pytest.lock'

# Not installed.
sys.modules['XenAPIPlugin'] = mocked_xen_api_plugin

# Mock yum globally, module is not necessarily present on the system.
sys.modules['yum'] = mocked_yum

sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', 'SOURCES', 'etc', 'xapi.d', 'plugins'))

pytest_plugins = ("pyfakefs",)

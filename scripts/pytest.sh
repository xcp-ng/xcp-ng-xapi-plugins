#!/bin/sh
# Run the test suite in a python container image (via prek, as the caller's uid).
# The image selects the python version, see the py27-pytest and py36-pytest hooks in .pre-commit-config.yaml.
# Not root: root bypasses file permissions (pyfakefs, /var/log access in configure_logging).
set -e

REPOSITORY_DIR=$(readlink -f "${0%/*}/..")

# replace HOME with a directory in the repository (gitignored), kept between runs as a cache.
# The python versions can share it: pip installs in lib/pythonX.Y.
# To update the dependencies, delete .pytest-home/
HOME="${REPOSITORY_DIR}/.pytest-home"
export HOME

# do not write bytecode files (to not pollute source directory)
PYTHONDONTWRITEBYTECODE=1
export PYTHONDONTWRITEBYTECODE

# Show python version
python --version

# Install dependencies (noop when already in $HOME)
pip install \
    --quiet \
    --disable-pip-version-check \
    --no-cache-dir \
    --user \
    pytest pyfakefs mock

# Call pytest
exec python -m pytest \
    -p no:cacheprovider \
    "${REPOSITORY_DIR}/tests"

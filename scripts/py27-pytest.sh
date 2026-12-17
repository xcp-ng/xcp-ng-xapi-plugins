#!/bin/sh
# Run the test suite with python 2.7, in the python:2.7 container image (via prek, as the caller's uid).
# Not root: root bypasses file permissions (pyfakefs, /var/log access in configure_logging).
set -e

REPOSITORY_DIR=$(readlink -f "${0%/*}/..")

# replace HOME with a directory in the repository (gitignored), kept between runs as a cache.
# To update the dependencies, delete .py27/
HOME="${REPOSITORY_DIR}/.py27"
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

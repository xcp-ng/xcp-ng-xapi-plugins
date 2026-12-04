#!/bin/sh
set -eu

if [ "${PYTHON27:-}" = "" ]; then
    if command -v "python2.7" >/dev/null 2>&1; then
        PYTHON27="python2.7"
    elif [ -e "${0%/*}/python2.7-docker.sh" ]; then
        PYTHON27="sh ${0%/*}/python2.7-docker.sh"
    else
        echo "error: no python2.7 interpreter found" >&2
        exit 1
    fi
fi

if [ $# -eq 0 ]; then
    echo "usage: $0 directory|file [...]" >&2
    exit 1
fi

for path in "$@"; do
    ${PYTHON27} -m compileall "${path}"
done

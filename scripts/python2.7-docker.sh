#!/bin/sh
set -eu

# Use DOCKER variable per default
# fallback to podman, docker (in order)
if [ "${DOCKER:-}" = "" ]; then
    if command -v podman >/dev/null 2>&1 ; then
        DOCKER=podman
    elif command -v docker >/dev/null 2>&1 ; then
        DOCKER=docker
    fi
fi

CURDIR=$(realpath .)

exec ${DOCKER} run \
    --attach=stdin,stdout,stderr \
    --volume="${CURDIR}:/curdir:Z" \
    --workdir="/curdir" \
    "python:2.7.9-slim" \
    python2.7 "$@"

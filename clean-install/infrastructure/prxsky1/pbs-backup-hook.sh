#!/bin/bash

set -euo pipefail

STORAGE="PBS-BCK2TB"
NAS="192.168.0.241"

[[ "${STOREID:-}" == "$STORAGE" ]] || exit 0

case "${1:-}" in
    job-init)
        if [[ "$(hostname -s)" == "prxovi1" ]]; then
            /usr/local/sbin/pbs-power-on.sh
        else
            ssh -n -o BatchMode=yes -o ConnectTimeout=5 \
                root@"$NAS" /usr/local/sbin/pbs-power-on.sh
        fi
        ;;
esac

exit 0

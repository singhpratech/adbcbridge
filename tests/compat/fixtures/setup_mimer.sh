#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
#
# Create the `mimer` matrix entry's user and databank inside a running Mimer SQL container.
#
#     tests/compat/fixtures/setup_mimer.sh [container]
#
# default: container compat-mimer-1 (what the compose service is named).
#
# Why it is needed: the image creates the database `mimerdb` with SYSADM as its only
# ident, and SYSADM owns no databank, so its first CREATE TABLE is refused with -12507,
# "SYSADM does not have any databank available (see CREATE DATABANK)".  The entry
# therefore connects as its own user, ADBC, who is given the right to create a databank
# and creates one; a user's tables go into the databank that user created.
# Re-running it on a container that already has the user reports the two "already
# exists" errors and changes nothing.
set -uo pipefail
C=${1:-compat-mimer-1}
PW=${MIMER_SYSADM_PASSWORD:-Adbc2026}

docker exec -i "$C" bsql -u SYSADM -p "$PW" mimerdb <<'SQL' | grep -vE '^\s*$|^SQL>'
CREATE IDENT adbc AS USER USING 'Adbc2026';
GRANT DATABANK TO adbc;
SQL
docker exec -i "$C" bsql -u ADBC -p Adbc2026 mimerdb <<'SQL' | grep -vE '^\s*$|^SQL>'
CREATE DATABANK adbcbank;
SQL
echo "setup_mimer.sh: user ADBC and databank ADBCBANK are in place"

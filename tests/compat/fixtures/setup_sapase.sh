#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
#
# Prepare the `sapase` matrix entry's server inside a running datagrip/sybase:16.0
# container: switch it to the utf8 character set and grow the test database.
#
#     tests/compat/fixtures/setup_sapase.sh [container]
#
# default: container compat-sapase-1 (what the compose service is named).  Run it once,
# after the container's log says "SYBASE INITIALIZED".  It takes about two minutes and
# restarts the container twice.
#
# Why each step is needed:
#
#   1. Character set.  The image's server runs iso_1, a single-byte character set, so a
#      UNIVARCHAR column takes the workload's emoji but the conversion of statement text
#      and parameters does not: the first insert fails with 2402, "Error converting
#      characters into server's character set".  `charset` loads the utf8 sort order,
#      and the two sp_configure calls make utf8 (id 190) with binary ordering (id 50)
#      the default.  Both options are static.  The first start after the change rebuilds
#      the system indexes and then shuts the server down by itself -- that is expected
#      -- so the container is restarted twice: once to do the rebuild, once to run.
#   2. Database size.  `testdb` is 48 MB, data and log together.  The 5,000-row ingest
#      fills the log (1105, "Can't allocate space for object 'syslogs'"), so the script
#      adds a 600 MB device, gives the database 300 MB of data and 150 MB of log on it,
#      and turns on `trunc log on chkpt` so the log empties itself between runs.
set -euo pipefail
C=${1:-compat-sapase-1}
ISQL='. /opt/sybase/SYBASE.sh; isql -Usa -PmyPassword -SMYSYBASE -w 250'

wait_ready() {
  for _ in $(seq 1 60); do
    if docker exec -i "$C" bash -c "$ISQL" <<<$'select 1\ngo' 2>/dev/null | grep -q '1 row affected'; then
      return 0
    fi
    sleep 5
  done
  echo "setup_sapase.sh: the server did not answer within five minutes" >&2
  return 1
}

wait_ready
cur=$(docker exec -i "$C" bash -c "$ISQL" <<'SQL' | tr -d ' \t' | grep -E '^(utf8|iso_1)$' || true
select name from master..syscharsets
 where id = (select value from master..sysconfigures where name = 'default character set id')
go
SQL
)
if [ "$cur" != "utf8" ]; then
  docker exec "$C" bash -c '. /opt/sybase/SYBASE.sh; cd $SYBASE/charsets/utf8 && charset -Usa -PmyPassword -SMYSYBASE binary.srt utf8' | tail -2
  docker exec -i "$C" bash -c "$ISQL" <<'SQL' | grep -iE 'msg|changed' || true
sp_configure "default character set id", 190
go
sp_configure "default sortorder id", 50, "utf8"
go
SQL
  docker restart -t 20 "$C" >/dev/null   # rebuilds the system indexes, then stops itself
  sleep 45
  docker restart -t 20 "$C" >/dev/null   # comes up on utf8
  wait_ready
fi

# sysusages.size counts logical pages (16 KB in this image), so the size test is in KB:
# a database already past 400 MB has been grown and is left alone on a second run.
docker exec -i "$C" bash -c "$ISQL" <<'SQL' | grep -iE 'msg [0-9]|extending|turned' || true
use master
go
if not exists (select 1 from master..sysdevices where name = 'data2')
  disk init name = 'data2', physname = '/opt/sybase/data/data2.dat', size = '600M'
go
if (select sum(size) from master..sysusages where dbid = db_id('testdb')) * (@@maxpagesize / 1024) < 400 * 1024
begin
  alter database testdb on data2 = 300 with override
  alter database testdb log on data2 = 150 with override
end
go
sp_dboption testdb, "trunc log on chkpt", true
go
use testdb
go
checkpoint
go
SQL
echo "setup_sapase.sh: character set utf8, testdb grown, log truncation on"

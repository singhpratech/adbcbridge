# SPDX-License-Identifier: Apache-2.0
"""BigQuery: SELECT * FROM tpch.lineitem (TPC-H SF1, 6,001,215 rows) through every route to Arrow.

Each measurement executes the query and consumes every record batch.  Seven iterations
per client; the figure is the mean of iterations 3-7.  Results and method are in
bench/BENCHMARKS.md ("BigQuery: TPC-H lineitem through every route").

Needs a project with a `tpch.lineitem` table (bq load the Parquet file DuckDB's dbgen
writes), a service-account key that can read it, and Google's ODBC driver for BigQuery:

    export GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json
    export BIGQUERY_ODBC_DRIVER=/path/to/lib/libgooglebigqueryodbc_sb64.so
    export SIMBAGOOGLEBIGQUERYODBCINI=/path/to/simba.googlebigqueryodbc.ini
    python bench/bigquery_lineitem.py <client> [iterations]

clients: bigquery-python, adbc-bigquery, adbc-bigquery-foundry (needs BIGQUERY_ADBC_DRIVER,
the library `dbc install bigquery` unpacks), adbcbridge-odbc, arrow-odbc, pyodbc, turbodbc.
BRIDGE_OPTS=key=value,key=value adds adbcBridge options, e.g.
BRIDGE_OPTS=adbc.odbc.max_bind_bytes=131072 for the block-fetch mode.
"""
import json, os, sys, time, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ["GOOGLE_APPLICATION_CREDENTIALS"]
_key = json.load(open(KEY))
PROJECT = os.environ.get("GOOGLE_CLOUD_PROJECT", _key["project_id"])
SA = _key["client_email"]
SIMBA = os.environ.get("BIGQUERY_ODBC_DRIVER", "")
BRIDGE = os.environ.get("BRIDGE_DRIVER", os.path.join(HERE, "..", "build", "libadbc_driver_odbc.so"))
CONN = ("Driver=%s;OAuthMechanism=0;Email=%s;KeyFilePath=%s;Catalog=%s;SQLDialect=1;%s"
        % (SIMBA, SA, KEY, PROJECT, os.environ.get("SIMBA_EXTRA", "")))
Q = os.environ.get("Q", "SELECT * FROM tpch.lineitem")
ROWS = int(os.environ.get("ROWS", "6001215"))
client = sys.argv[1]
iters = int(sys.argv[2]) if len(sys.argv) > 2 else 7

def consume(reader):
    n = 0
    for batch in reader:
        n += batch.num_rows
    return n

def run_adbc_bigquery():
    import adbc_driver_bigquery as b, adbc_driver_bigquery.dbapi as d
    con = d.connect({b.DatabaseOptions.AUTH_TYPE.value: b.DatabaseOptions.AUTH_VALUE_JSON_CREDENTIAL_FILE.value,
                     b.DatabaseOptions.AUTH_CREDENTIALS.value: KEY,
                     b.DatabaseOptions.PROJECT_ID.value: PROJECT,
                     b.DatabaseOptions.DATASET_ID.value: "tpch"})
    cur = con.cursor()
    def one():
        cur.execute(Q); return consume(cur.fetch_record_batch())
    return one

def run_adbc_bigquery_foundry():
    # The ADBC Driver Foundry's BigQuery driver, as `dbc install bigquery` unpacks it.
    from adbc_driver_manager import dbapi
    con = dbapi.connect(driver=os.environ["BIGQUERY_ADBC_DRIVER"], db_kwargs={
        "adbc.bigquery.sql.auth_type": "adbc.bigquery.sql.auth_type.json_credential_file",
        "adbc.bigquery.sql.auth_credentials": KEY,
        "adbc.bigquery.sql.project_id": PROJECT,
        "adbc.bigquery.sql.dataset_id": "tpch"}, autocommit=True)
    cur = con.cursor()
    def one():
        cur.execute(Q); return consume(cur.fetch_record_batch())
    return one

def run_bq_python():
    from google.cloud import bigquery
    c = bigquery.Client.from_service_account_json(KEY, project=PROJECT)
    return lambda: consume(c.query(Q).result().to_arrow_iterable(bqstorage_client=bq_storage(c)))

def bq_storage(c):
    from google.cloud import bigquery_storage
    return bigquery_storage.BigQueryReadClient(credentials=c._credentials)

def run_bridge():
    from adbc_driver_manager import dbapi
    kw = {"uri": CONN, "adbc.odbc.delegate": "never"}
    kw.update(dict(x.split("=", 1) for x in os.environ.get("BRIDGE_OPTS", "").split(",") if x))
    con = dbapi.connect(driver=BRIDGE, db_kwargs=kw, autocommit=True)
    cur = con.cursor()
    def one():
        cur.execute(Q); return consume(cur.fetch_record_batch())
    return one

def run_arrow_odbc():
    from arrow_odbc import read_arrow_batches_from_odbc
    return lambda: consume(read_arrow_batches_from_odbc(query=Q, connection_string=CONN, batch_size=65536))

def run_pyodbc():
    import pyodbc, pyarrow as pa
    con = pyodbc.connect(CONN, autocommit=True)
    cur = con.cursor()
    def one():
        cur.execute(Q); names = [c[0] for c in cur.description]; n = 0
        while True:
            rows = cur.fetchmany(65536)
            if not rows: break
            n += pa.RecordBatch.from_arrays([pa.array(col) for col in zip(*rows)], names=names).num_rows
        return n
    return one

def run_turbodbc():
    # autocommit on: with it off the driver sends a transaction statement BigQuery refuses
    import turbodbc
    con = turbodbc.connect(connection_string=CONN, turbodbc_options=turbodbc.make_options(autocommit=True))
    cur = con.cursor()
    def one():
        cur.execute(Q); n = 0
        for t in cur.fetcharrowbatches():
            n += t.num_rows
        return n
    return one

clients = {"adbc-bigquery": run_adbc_bigquery, "adbc-bigquery-foundry": run_adbc_bigquery_foundry, "bigquery-python": run_bq_python,
           "adbcbridge-odbc": run_bridge, "arrow-odbc": run_arrow_odbc, "pyodbc": run_pyodbc, "turbodbc": run_turbodbc}
one = clients[client]()
times = []
for i in range(iters):
    t = time.perf_counter(); n = one(); dt = time.perf_counter() - t
    assert n == ROWS, n
    times.append(dt); print("%s iteration %d: %.3f s (%d rows)" % (client, i + 1, dt, n), flush=True)
if len(times) >= 7:
    print("%s MEAN(3-7) %.3f s" % (client, statistics.mean(times[2:7])), flush=True)

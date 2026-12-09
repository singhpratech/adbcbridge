# SPDX-License-Identifier: Apache-2.0
"""DuckDB: SELECT * FROM lineitem (TPC-H SF1, 6,001,215 rows) through every route to Arrow.

Each measurement executes the query and consumes every record batch.  Seven iterations
per client; the figure is the mean of iterations 3-7.  Results and method are in
bench/BENCHMARKS.md ("DuckDB: TPC-H lineitem through every route").

    python -c "import duckdb; c = duckdb.connect('tpch1.duckdb'); \
               c.execute('INSTALL tpch'); c.execute('LOAD tpch'); c.execute('CALL dbgen(sf=1)')"
    DUCKDB_FILE=tpch1.duckdb DUCKDB_ODBC_DRIVER=/path/to/libduckdb_odbc.so \
        python bench/duckdb_lineitem.py <client> [iterations]

clients: adbc-duckdb, duckdb-python, adbcbridge-odbc, adbcbridge-delegated, arrow-odbc,
pyodbc, turbodbc, turbodbc-stop (leaves the fetch loop at the last row), and the
-unordered variants (SET preserve_insertion_order=false).
"""
import os, sys, time, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.abspath(os.environ.get("DUCKDB_FILE", "tpch1.duckdb"))
ODBC = os.environ["DUCKDB_ODBC_DRIVER"]
BRIDGE = os.environ.get("BRIDGE_DRIVER", os.path.join(HERE, "..", "build", "libadbc_driver_odbc.so"))
CONN = "Driver=%s;Database=%s;" % (ODBC, DB)
Q = os.environ.get("Q", "SELECT * FROM lineitem")
ROWS = int(os.environ.get("ROWS", "6001215"))
client = sys.argv[1]
iters = int(sys.argv[2]) if len(sys.argv) > 2 else 7

def consume(reader):
    n = 0
    for batch in reader:
        n += batch.num_rows
    return n

def run_duckdb_python(unordered=False):
    import duckdb
    con = duckdb.connect(DB, read_only=True)
    if unordered: con.execute("SET preserve_insertion_order=false")
    return lambda: consume(con.sql(Q).to_arrow_reader(122880))

def run_adbc_duckdb(unordered=False):
    import adbc_driver_duckdb.dbapi as d
    con = d.connect(DB)
    cur = con.cursor()
    if unordered: cur.execute("SET preserve_insertion_order=false"); cur.fetchall()
    def one():
        cur.execute(Q); return consume(cur.fetch_record_batch())
    return one

def run_bridge(delegate, unordered=False):
    from adbc_driver_manager import dbapi
    kw = {"uri": CONN, "adbc.odbc.delegate": delegate}
    if delegate == "always":
        # the same DuckDB 2.0.1 library the adbc-duckdb client uses, so the engine is identical
        import adbc_driver_duckdb
        kw["adbc.odbc.delegate.driver"] = adbc_driver_duckdb.driver_path()
        kw["adbc.odbc.delegate.allow_paths"] = "true"
    con = dbapi.connect(driver=BRIDGE, db_kwargs=kw, autocommit=True)
    info = con.adbc_get_info()
    print("served by: %s %s" % (info.get("driver_name"), info.get("driver_version")), flush=True)
    cur = con.cursor()
    if unordered: cur.execute("SET preserve_insertion_order=false"); cur.fetchall()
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

def run_turbodbc(stop_at_rows=False):
    # stop_at_rows: leave the loop once every row has arrived.  DuckDB ODBC 2.0.1.0 returns
    # SQL_NO_DATA at the end of a result and leaves the rows-fetched buffer at the last
    # rowset's count; turbodbc 5.4.0 takes the end from that count, so its loop does not end.
    import turbodbc
    con = turbodbc.connect(connection_string=CONN)
    cur = con.cursor()
    def one():
        cur.execute(Q); n = 0
        for t in cur.fetcharrowbatches():
            n += t.num_rows
            if stop_at_rows and n >= ROWS: break
        return n
    return one

clients = {
    "adbc-duckdb": run_adbc_duckdb,
    "adbc-duckdb-unordered": lambda: run_adbc_duckdb(True),
    "duckdb-python": run_duckdb_python,
    "duckdb-python-unordered": lambda: run_duckdb_python(True),
    "adbcbridge-odbc": lambda: run_bridge("never"),
    "adbcbridge-delegated": lambda: run_bridge("always"),
    "adbcbridge-delegated-unordered": lambda: run_bridge("always", True),
    "arrow-odbc": run_arrow_odbc,
    "pyodbc": run_pyodbc,
    "turbodbc": run_turbodbc,
    "turbodbc-stop": lambda: run_turbodbc(True),
}
one = clients[client]()
times = []
for i in range(iters):
    t = time.perf_counter(); n = one(); dt = time.perf_counter() - t
    assert n == ROWS, n
    times.append(dt); print("%s iteration %d: %.3f s (%d rows)" % (client, i + 1, dt, n), flush=True)
if len(times) >= 7:
    print("%s MEAN(3-7) %.3f s" % (client, statistics.mean(times[2:7])), flush=True)

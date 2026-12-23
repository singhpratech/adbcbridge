# adbcBridge

[![ADBC docs](https://img.shields.io/badge/Apache_Arrow_ADBC_docs-listed-0B7285)](https://arrow.apache.org/adbc/main/integrations.html)
[![QuestDB docs](https://img.shields.io/badge/QuestDB_docs-integration_page-0B7285)](https://questdb.com/docs/integrations/other/adbcbridge/)
[![ClickHouse docs](https://img.shields.io/badge/ClickHouse_docs-client_libraries-0B7285)](https://clickhouse.com/docs/integrations/language-clients/third-party/client-libraries)
[![ArcadeDB docs](https://img.shields.io/badge/ArcadeDB_docs-compatible_tools-0B7285)](https://docs.arcadedb.com/arcadedb/tools/tools#adbcbridge)
[![OpenSearch](https://img.shields.io/badge/OpenSearch-community_projects-0B7285)](https://opensearch.org/projects/adbcbridge/)
[![CI](https://github.com/singhpratech/adbcbridge/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/singhpratech/adbcbridge/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/adbcbridge)](https://pypi.org/project/adbcbridge/)
[![crates.io](https://img.shields.io/crates/v/adbcbridge)](https://crates.io/crates/adbcbridge)
[![NuGet](https://img.shields.io/nuget/v/AdbcBridge)](https://www.nuget.org/packages/AdbcBridge)
[![Maven Central](https://img.shields.io/maven-central/v/org.adbcbridge/adbcbridge)](https://central.sonatype.com/artifact/org.adbcbridge/adbcbridge)
[![Go Reference](https://pkg.go.dev/badge/github.com/singhpratech/adbcbridge/go.svg)](https://pkg.go.dev/github.com/singhpratech/adbcbridge/go)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

**An [ADBC](https://arrow.apache.org/adbc/) driver for any ODBC data source** —
listed on the Apache Arrow ADBC [Tools & Integrations](https://arrow.apache.org/adbc/main/integrations.html) page.
One plain-C11 shared library that turns every ODBC driver on your machine into an
Arrow-native ADBC driver — columnar record batches out, bulk ingest in — from Python,
Rust, Go, Java, C#, R and anything else that speaks the ADBC driver manager.

**In QuestDB's documentation:** an [adbcBridge integration page](https://questdb.com/docs/integrations/other/adbcbridge/)
since 2026-11-06, written and sent from here ([questdb/documentation#564](https://github.com/questdb/documentation/pull/564)),
reviewed and merged by QuestDB, and announced the same day on their LinkedIn:
*[New entry in the QuestDB third-party integrations list: adbcBridge](https://www.linkedin.com/posts/questdb_questdb-activity-7524524689596121088-uO9b)*, in their words: “Our own clients that hand you Arrow over QWP are C and C++, Rust, Python and Ruby. If you work in C#, Java, Go or TypeScript, or in a tool that takes any ADBC driver, this is how you get there. It comes in two flavours. On QuestDB 10 or newer, a native driver that speaks QWP and gives you Arrow batches for both reads and bulk ingest. On QuestDB 9 or older, an ODBC bridge over PGWire, which is also the one to pick when a single driver has to serve several databases.”
[How the page came about](https://adbcbridge.org/notes/questdb-docs-adbcbridge/).

**In ClickHouse's documentation:** adbcBridge is listed among the
[third-party client libraries](https://clickhouse.com/docs/integrations/language-clients/third-party/client-libraries) under Python,
Go, Rust, Java and C# since 2026-11-18, from two docs pull requests sent from here and merged by
ClickHouse ([ClickHouse/ClickHouse#132188](https://github.com/ClickHouse/ClickHouse/pull/132188),
[#132835](https://github.com/ClickHouse/ClickHouse/pull/132835)). It stands next to ClickHouse's own
ADBC driver as one more way in: the route through clickhouse-odbc, whose 1.6.0 release carries two
fixes from here ([#586](https://github.com/ClickHouse/clickhouse-odbc/pull/586),
[#588](https://github.com/ClickHouse/clickhouse-odbc/pull/588)).

**In ArcadeDB's documentation:** adbcBridge is listed among the
[compatible tools](https://docs.arcadedb.com/arcadedb/tools/tools#adbcbridge) since 2026-11-20, and the
[PostgreSQL protocol page](https://docs.arcadedb.com/arcadedb/how-to/connectivity/postgres) has an Apache Arrow
(ADBC) section, from a docs pull request sent from here and merged by ArcadeDB
([ArcadeData/arcadedb-docs#573](https://github.com/ArcadeData/arcadedb-docs/pull/573)). That section names the
Apache Arrow ADBC PostgreSQL driver first: on ArcadeDB's current release adbcBridge reaches the server through
its hand-off to that driver, and from the next release the route through psqlodbc works as well; the entry
gives the release numbers.

**On opensearch.org:** adbcBridge is listed among OpenSearch's
[community projects](https://opensearch.org/community-projects/) since 2026-12-16, with
[a page of its own](https://opensearch.org/projects/adbcbridge/), from a pull request sent from here and
approved by OpenSearch ([opensearch-project/project-website#4276](https://github.com/opensearch-project/project-website/pull/4276)).
It is the route through the OpenSearch SQL ODBC driver and the SQL plugin, read-only, tested on Linux and
Windows. That driver carries four fixes from here: three in its 1.7.0.0 release
([#104](https://github.com/opensearch-project/sql-odbc/pull/104),
[#105](https://github.com/opensearch-project/sql-odbc/pull/105),
[#115](https://github.com/opensearch-project/sql-odbc/pull/115)) and one merged for the next
([#138](https://github.com/opensearch-project/sql-odbc/pull/138)). OpenSearch's
[ODBC documentation page](https://docs.opensearch.org/latest/sql-and-ppl/sql/odbc/) has its Linux section from
here as well ([opensearch-project/documentation-website#13491](https://github.com/opensearch-project/documentation-website/pull/13491)).

**Integrated in [omniload](https://github.com/panodata/omniload):** the dlt-based loader ships an
`adbcbridge` SQL backend since [v0.17.0](https://github.com/panodata/omniload/releases/tag/v0.17.0),
released 2026-09-17 — `pip install "omniload[adbcbridge]"`, then
`omniload ingest --sql-backend adbcbridge`. Requested, reviewed and merged by its maintainers the
same day, and carried by every release since. It is a declared extra of the published package
(`adbcbridge>=0.1.5,<0.2`), and of omniload's own `full` and `test` extras. [How it was built and tested](https://adbcbridge.org/notes/omniload-adbcbridge-backend/) ·
[omniload's handbook page](https://omniload.readthedocs.io/getting-started/sql-backends.html).

**Written up by ArcadeDB:** *[ArcadeDB in the Apache Arrow Ecosystem, Through Its PostgreSQL Wire
Protocol](https://arcadedb.com/blog/arcadedb-apache-arrow-adbc-postgresql-wire/)* (2026-09-21) is
their own account of the integration, and of the four protocol gaps this driver found in their
PostgreSQL wire. All four are now fixed: one by a pull request from here
([#7815](https://github.com/ArcadeData/arcadedb/pull/7815)), and the last of them,
[#8090](https://github.com/ArcadeData/arcadedb/issues/8090) — a timestamp stored as `NULL` under a
successful `INSERT` — within a day of being filed. All four ship in ArcadeDB 26.10.1 and were
re-verified here on the 26.11.1 release (2026-11-07).
[The release retest](https://adbcbridge.org/notes/arcadedb-26-11-1-release-retest/).

Site and docs: <https://adbcbridge.org> · Launch write-up with the numbers:
<https://theaivibe.org/blog/adbcbridge-apache-arrow-adbc-driver-for-any-odbc-database> ·
Write-up on the ADBC docs listing:
<https://theaivibe.org/blog/adbcbridge-listed-apache-arrow-adbc-official-integrations-page>

```
Python / R / Go / Rust / Java / C#
        │  ADBC driver manager
        ▼
 libadbc_driver_odbc.so   ← adbcBridge
        │  ODBC API (unixODBC / iODBC / Windows DM)
        ▼
 Db2 · Oracle · Teradata · SQL Server · Vertica · SAP HANA · Informix · Access ·
 Snowflake · Redshift · SQLite · anything with an ODBC driver
```

*(the names above are what ODBC reaches; the 56 actually verified are in
[`docs/COMPATIBILITY.md`](docs/COMPATIBILITY.md))*

Native ADBC drivers exist for a handful of databases. The other few hundred ship an ODBC
driver and nothing else. adbcBridge sits between the ADBC driver manager and that ODBC
driver and does the columnar work once, in C, for all of them — and where a native ADBC
driver *is* installed, it [hands the connection over](docs/how-it-works/delegation.md) so
you get native speed from the same install.

## Measured, not claimed

- **56 databases on Linux, 47 on macOS (Apple Silicon), 50 on Windows** pass one
  workload — types, NULLs, Unicode in parameters and in statement text, bulk ingest,
  batched reads, catalog, error mapping — against a real server or file; every cell that
  is not a pass names its reason. [`docs/COMPATIBILITY.md`](docs/COMPATIBILITY.md)
- **Five languages × 53 databases on one binary** — Python, Rust, C#, Java and Go,
  261 of 265 cells on Linux, 215 of 225 on macOS, 219 of 240 on Windows, every empty cell
  explained. [`bench/LANGUAGE_BENCHMARKS.md`](bench/LANGUAGE_BENCHMARKS.md)
- **1.2–1.5× the native PostgreSQL ADBC driver** on a 1,000,000-row read split over eight
  connections — on a quiet host; 0.97× on a busy one, 0.60× on an M4 Max. Bulk ingest does
  not beat native (0.73–1.02×) and cannot over ODBC.
  [`docs/how-it-works/performance.md`](docs/how-it-works/performance.md)
- **Four ordinary laptops, never idle** — every number names its host and the load it was
  taken under. [`bench/README.md`](bench/README.md)
- **Bugs found upstream are filed with reproductions** — 38 reports as of 2026-12-23 across eighteen
  projects (unixODBC, Virtuoso, Arrow Flight SQL ODBC, Firebird ODBC, taos-odbc, Doris,
  clickhouse-odbc, MySQL Connector/ODBC, Ignite, OpenSearch, QuestDB, CrateDB, psqlodbc,
  Materialize, SingleStore Connector/ODBC, ArcadeDB, DuckDB ODBC, FreeTDS); twenty-two are fixed
  upstream, in a release or on the project's main branch.
  [`docs/UPSTREAM.md`](docs/UPSTREAM.md)

## Quick start

```sh
./install.sh --drivers                        # build + install into ~/.local; --drivers adds the
                                              # SQLite, PostgreSQL, MariaDB and ClickHouse ODBC drivers
pip install adbc-driver-manager pyarrow
```

```python
import adbc_driver_manager.dbapi as dbapi

conn = dbapi.connect(driver="odbc", db_kwargs={"uri": "Driver=SQLite3;Database=my.db;"})
with conn.cursor() as cur:
    cur.execute("SELECT 42 AS answer")
    print(cur.fetch_arrow_table())
```

`install.sh` puts the library in `~/.local/lib` and a driver manifest in
`~/.config/adbc/drivers/odbc.toml` (`~/Library/Application Support/ADBC/Drivers/` on
macOS), a directory the ADBC driver manager already searches — so `driver="odbc"`
resolves with nothing else set. `uri` is an ODBC connection string; `Driver=` takes a
registered ODBC driver name or the path to its library. Prebuilt libraries and Python
wheels for Linux x86_64/aarch64, macOS arm64/x86_64 and Windows x64 are attached to every
[release](https://github.com/singhpratech/adbcbridge/releases); `pip install adbcbridge`
from PyPI follows.

Once the manifest is installed, every ADBC binding loads the driver by the name `odbc`:

| Language | How to name the driver |
|---|---|
| Python | `dbapi.connect(driver="odbc", db_kwargs={"uri": ...})` |
| R | `adbc_driver("odbc")`, then `adbc_database_init(drv, uri = ...)` (`adbcdrivermanager`) |
| Go | `drivermgr.Driver{}` → `NewDatabase(map[string]string{"driver": "odbc", "uri": ...})` |
| Rust | `ManagedDriver::load_from_name("odbc", None, AdbcVersion::V110, LOAD_FLAG_DEFAULT, None)` |
| Java | `JniDriver.PARAM_DRIVER.set(params, "odbc")` (`adbc-driver-jni`) |
| C# | `AdbcDriverManager.FindLoadDriver("odbc")` (`Apache.Arrow.Adbc.DriverManager`) |

## Use it from every language

One library, loaded by name from every binding. Four of the five packages below — the
wheel, the crate, the nupkg and the jar — are built and attached by the release workflow
(which tests the crate; the bindings' own suites live under `tests/`), and the Go module
comes from the tagged source; the full page for each language covers options, parameters,
bulk ingest, metadata, errors and known limitations.

### Python

```sh
pip install adbcbridge                                  # PyPI; the same wheels are on the release page
```
```python
import adbcbridge
conn = adbcbridge.connect(uri="Driver=SQLite3;Database=my.db;")
with conn.cursor() as cur:
    cur.execute("SELECT 42 AS answer"); print(cur.fetch_arrow_table())
```
The wheel bundles the driver library and loads the ODBC driver before pyarrow can get in
its way. Full page: [`docs/languages/python.md`](docs/languages/python.md).

### Rust

```toml
[dependencies]
adbcbridge = "0.1.5"                                    # crates.io; the default `bundled` feature compiles the driver
```
```rust
let mut driver = adbcbridge::load()?;               // compiles the driver from bundled sources
let database = driver.new_database_with_opts([(OptionDatabase::Uri, "Driver=SQLite3;Database=first.db;".into())])?;
let mut statement = database.new_connection()?.new_statement()?;
statement.set_sql_query("SELECT 42 AS answer")?;
for batch in statement.execute()? { println!("{} row(s)", batch?.num_rows()); }
```
Full page: [`docs/languages/rust.md`](docs/languages/rust.md).

### C#

```sh
dotnet add package AdbcBridge --version 0.1.5          # nuget.org; the .nupkg is on the release page too
```
```csharp
using AdbcConnection connection = Driver.Connect("Driver=SQLite3;Database=first.db;");
using AdbcStatement statement = connection.CreateStatement();
statement.SqlQuery = "SELECT 42 AS answer";
IArrowArrayStream stream = (IArrowArrayStream)statement.ExecuteQuery().Stream;
```
`netstandard2.0` and `net8.0`; the library ships as `runtimes/<rid>/native/` assets.
Full page: [`docs/languages/csharp.md`](docs/languages/csharp.md).

### Java

```xml
<dependency><groupId>org.adbcbridge</groupId><artifactId>adbcbridge</artifactId><version>0.1.5</version></dependency>
```
```java
try (RootAllocator allocator = new RootAllocator();
     AdbcDatabase database = AdbcBridge.open(allocator, "Driver=SQLite3;Database=first.db;", null);
     AdbcConnection connection = database.connect();
     AdbcStatement statement = connection.createStatement()) {
  statement.setSqlQuery("SELECT 42 AS answer");
  try (AdbcStatement.QueryResult result = statement.executeQuery()) { /* result.getReader() */ }
}
```
On Maven Central since 2026-09-04; the jar carries the natives for all four platforms and
pulls its ADBC and Arrow dependencies in transitively. JDK 17+ needs
`--add-opens=java.base/java.nio=ALL-UNNAMED`.
Full page: [`docs/languages/java.md`](docs/languages/java.md).

### Go

```sh
go get github.com/singhpratech/adbcbridge/go        # cgo: needs a C compiler
```
```go
db, err := adbcbridge.Open(ctx, memory.DefaultAllocator, "Driver=SQLite3;Database=first.db;", nil)
cnxn, err := db.Open(ctx)
stmt, err := cnxn.NewStatement()
err = stmt.SetSqlQuery("SELECT 42 AS answer")
rdr, _, err := stmt.ExecuteQuery(ctx)
```
The module carries no binary: the library comes from `install.sh`, a release download or
the manifest, or is embedded with `-tags adbcbridge_embed`.
Full page: [`docs/languages/go.md`](docs/languages/go.md).

### TypeScript and JavaScript (Node.js)

Through the Apache Arrow project's Node.js ADBC driver manager, no package of our own needed —
[`docs/languages/typescript.md`](docs/languages/typescript.md):

```typescript
import { AdbcDatabase } from '@apache-arrow/adbc-driver-manager'   // npm i @apache-arrow/adbc-driver-manager apache-arrow

const db = new AdbcDatabase({ driver: 'odbc', databaseOptions: { 'adbc.odbc.connection_string': 'Driver=…' } })
const conn = await db.connect()
const table = await conn.query('SELECT …')          // an apache-arrow Table
```

### C, C++ and R

The C ABI directly — `dlopen` + `AdbcDriverInit`, or the ADBC driver manager —
[`docs/languages/c.md`](docs/languages/c.md); and R through `adbcdrivermanager` —
[`docs/languages/r.md`](docs/languages/r.md).

## Documentation

Everything below except the benchmark index lives under [`docs/`](docs/index.md);
`mkdocs.yml` renders those files as a site with sidebar navigation.

**Getting started** — [Overview](docs/index.md) ·
[Install on Linux](docs/getting-started/install-linux.md) ·
[Install on macOS](docs/getting-started/install-macos.md) ·
[Install on Windows](docs/getting-started/install-windows.md) ·
[Your first query, in six languages](docs/getting-started/first-query.md) ·
[QuestDB over QWP, the native driver](docs/getting-started/questdb-qwp.md)

**Use it from** — [Python](docs/languages/python.md) · [Rust](docs/languages/rust.md) ·
[.NET (C#)](docs/languages/csharp.md) · [Java](docs/languages/java.md) ·
[Go](docs/languages/go.md) · [TypeScript (Node.js)](docs/languages/typescript.md) · [C and C++](docs/languages/c.md) · [R](docs/languages/r.md)

**How it works** — [Performance, with the conditions attached](docs/how-it-works/performance.md) ·
[Native delegation](docs/how-it-works/delegation.md) ·
[Partitioned reads](docs/how-it-works/partitioned-reads.md) ·
[Prefetch](docs/how-it-works/prefetch.md) ·
[Connection keywords set for you](docs/how-it-works/connection-keywords.md)

**Reference** — [Options and environment variables](docs/reference/options.md) ·
[Connection strings, per entry](docs/reference/connection-strings.md) ·
[Type mapping](docs/reference/types.md) · [Driver quirks and why](docs/reference/quirks.md) ·
[Build, install and the driver manifest](docs/reference/install.md) ·
[Building from source and testing](docs/reference/building.md) ·
[Troubleshooting](docs/TROUBLESHOOTING.md)

**Project** — [Compatibility, 56 databases × 3 operating systems](docs/COMPATIBILITY.md) ([as JSON](docs/compatibility.json)) ·
[Benchmarks, by OS](bench/README.md) · [Upstream](docs/UPSTREAM.md) ·
[Roadmap](docs/ROADMAP.md) · [FAQ](docs/community/faq.md) ·
[Contributing](docs/community/contributing.md) ·
[Security and release verification](docs/community/security.md)

## What it does

- `SELECT` → Arrow record batches: columns bound once with `SQLBindCol` into rowsets of up
  to 8 MiB, copied column-at-a-time; UTF-16 → UTF-8, decimals → `decimal128`, long and
  unbounded columns chunked through `SQLGetData`.
- Types: bool, int8–64 (and unsigned), float/double, char/varchar/nvarchar, binary, date,
  time, timestamp (µs/ns), decimal — [type mapping](docs/reference/types.md).
- DML with `rows_affected`, prepared statements, autocommit / commit / rollback;
  `GetInfo`, `GetObjects`, `GetTableTypes`, `GetTableSchema`; structured ODBC errors
  (SQLSTATE + native code).
- Parameter binding (`Bind`/`BindStream`) and bulk ingest: parameter arrays or multi-row
  `INSERT` (or Oracle's `INSERT ALL`, or Firebird's `UNION ALL SELECT`), probed once per
  connection, fanned out over up to 64 connections —
  [performance](docs/how-it-works/performance.md#bulk-ingest).
- [Partitioned reads](docs/how-it-works/partitioned-reads.md) (`ExecutePartitions`: `ctid`
  on a PostgreSQL heap, key range elsewhere, `yb_hash_code()` on YugabyteDB) and a
  [prefetch](docs/how-it-works/prefetch.md) pipeline.
- ADBC 1.0.0 and 1.1.0 ABI; discoverable by name through an ADBC driver manifest on
  Linux, macOS and Windows.
- [Native delegation](docs/how-it-works/delegation.md): a connection string that names a
  database with a native ADBC driver (PostgreSQL, SQLite, DuckDB, Snowflake, BigQuery,
  Flight SQL) is handed to that driver, when it is installed.
- Every ODBC driver quirk that the 56 databases needed is detected from the driver's own
  name and handled — [driver quirks](docs/reference/quirks.md).

## Language packages

One driver library, five packages that find and load it. Four of them — the wheel, the
crate, the nupkg and the jar — are built and attached to every
[release](https://github.com/singhpratech/adbcbridge/releases) together with the bare
libraries (the release workflow tests the crate; the bindings' own suites live under
`tests/`); the Go module is fetched with `go get` from the tagged source (`go/v0.1.5`,
the sub-module tag). The wheel is on [PyPI](https://pypi.org/project/adbcbridge/),
the crate on [crates.io](https://crates.io/crates/adbcbridge) and the nupkg on
[nuget.org](https://www.nuget.org/packages/AdbcBridge) and the jar on
[Maven Central](https://central.sonatype.com/artifact/org.adbcbridge/adbcbridge) (all 0.1.5).

| Language | Package | What it gives you | Where |
|---|---|---|---|
| Python | `adbcbridge` wheel, `py3-none-<platform>` with the library bundled | `adbcbridge.connect(uri=...)` → `adbc_driver_manager.dbapi` connection; `adbcbridge` CLI | [`python/`](python/README.md) · [docs](docs/languages/python.md) |
| Rust | `adbcbridge` crate; the default `bundled` feature compiles the driver from the sources carried in the crate | `adbcbridge::load()?` → `ManagedDriver` | [`rust/`](rust/README.md) · [docs](docs/languages/rust.md) |
| C# | `AdbcBridge` NuGet (netstandard2.0, net8.0) with `runtimes/<rid>/native/` assets | `Driver.Load()`, `Driver.Connect(connectionString)` | [`csharp/`](csharp/README.md) · [docs](docs/languages/csharp.md) |
| Java | `org.adbcbridge:adbcbridge` over `adbc-driver-jni`, natives inside the jar | `AdbcBridge.driver(allocator)`, `AdbcBridge.open(...)` | [`java/`](java/README.md) · [docs](docs/languages/java.md) |
| Go | `github.com/singhpratech/adbcbridge/go` over `drivermgr` (cgo) | `adbcbridge.NewDriver(alloc)`, `adbcbridge.Open(...)` | [`go/`](go/README.md) · [docs](docs/languages/go.md) |

Each package resolves the library in the same order: an explicit override
(`ADBC_ODBC_DRIVER` everywhere; `ADBCBRIDGE_LIBRARY` too in Rust, C#, Java and Go, and the
`adbcbridge.library` property in Java), a copy shipped inside the package, the ADBC driver
manifest named `odbc`, the usual install directories, then a `build/` tree next to a
checkout — and each raises an error when it cannot; Rust, C#, Java and Go list every
place they looked.

## Status and roadmap

Early (0.1.5). Working: everything under *What it does*, on Linux, macOS (arm64) and
Windows (x64 and Win32 built and tested in CI on every push); 0.1.5 on PyPI, crates.io,
nuget.org and Maven Central. The ADBC Driver
Foundry validation suite passes on PostgreSQL apart from declared server limits
([`tests/validation/RESULTS.md`](tests/validation/RESULTS.md)). A second bridge,
`adbc_driver_questdb`, speaks QuestDB 10's native wire protocol (QWP) through QuestDB's
own C client: [docs/getting-started/questdb-qwp.md](docs/getting-started/questdb-qwp.md).
Next: a JDBC bridge on the same model — [`docs/ROADMAP.md`](docs/ROADMAP.md).

## Upstream: giving back

Running 56 databases through one driver, 43 of them on three operating systems, finds defects that
belong to other projects. They are reported with a reproduction that needs no adbcBridge
in the stack — [lurcher/unixODBC#239](https://github.com/lurcher/unixODBC/issues/239)
(the driver manager aborts on the first SQL error from a 4-byte-`SQLWCHAR` driver; the
maintainer committed a check the same day),
[openlink/virtuoso-opensource#1469](https://github.com/openlink/virtuoso-opensource/issues/1469)
and [dremio/warpdrive#16](https://github.com/dremio/warpdrive/issues/16). The full record,
filed or not yet, is [`docs/UPSTREAM.md`](docs/UPSTREAM.md).

## Contributing

[`docs/community/contributing.md`](docs/community/contributing.md) — how the code is laid
out, how to add a database to the matrix or a driver quirk, how to run the tests; the
short version is [`CONTRIBUTING.md`](CONTRIBUTING.md). Bring a database with an ODBC
driver that is not in the list, or a binding you want measured: the matrix is one Python
file and a `docker-compose` service per database. Security problems go through
[private vulnerability reporting](https://github.com/singhpratech/adbcbridge/security/advisories/new),
not the issue tracker; [`SECURITY.md`](SECURITY.md) has the policy, the support window and
how to verify a download.

## License

Apache-2.0. See `NOTICE` for vendored Apache Arrow components.

# Commerce Intelligence Platform

**Commerce analytics · Python, PostgreSQL and dbt · Synthetic data only**

[![Python and dbt checks](https://github.com/dutuvalentin16-dev/commerce-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/dutuvalentin16-dev/commerce-intelligence/actions/workflows/ci.yml)

Local end-to-end verification completed on 2026-11-11: **14 dbt models, 51 dbt data
tests and 19 Python tests passed** on PostgreSQL 16 / Python 3.11. CSV-to-mart
reconciliation and the dashboard's five displayed KPIs were verified. GitHub Actions
also passed on Ubuntu / Python 3.11: [verified CI run](https://github.com/dutuvalentin16-dev/commerce-intelligence/actions/workflows/ci.yml).
[Live demo](https://dutuvalentin16-dev.github.io/commerce-intelligence/) · [Source code](https://github.com/dutuvalentin16-dev/commerce-intelligence)
Read the [case study](docs/case-study.md), [model contracts](docs/data-model.md),
[10-minute demo](docs/demo-guide.md).

An end-to-end ecommerce analytics pipeline with Python ingestion, PostgreSQL, dimensional dbt models, aggregate transformations, automated data tests, GitHub Actions and a Streamlit dashboard.

> All customer, order and session data are synthetic. Monetary values use fictional RON; reported results describe the generated dataset, not actual business performance.

## Version 2 — reporting workspace

### Marketing intelligence
The public demo compares conversion-session, first-touch and linear revenue attribution
within a 30-day observed journey, with exact integer-cent allocation and source
reconciliation. It includes a modeled paid-media spend/ROAS scenario and first-observed
purchase-month cohorts. No real campaign performance, causal lift, or lifetime acquisition
is claimed. Only channel and cohort aggregates are exported; no customer IDs are published.
See [methodology](docs/marketing-methodology.md).

### Optional public API connector
Fetch official ECB RON-per-EUR reference observations independently of the synthetic demo:

```bash
python -m commerce_pipeline.ecb_reference --start 2026-01-01 --end 2026-03-31
```

The cache is ignored by Git and not published. It is intentionally not used to convert
fictional revenue. See [ECB API documentation](https://data.ecb.europa.eu/help/api/data-examples).
The connector has offline validation tests; the live request is optional.

### Browser acceptance
CI runs Chromium at desktop/mobile sizes, tests both themes, attribution controls,
navigation, filtering and CSV download, and uploads screenshots as workflow artifacts.

The public workspace adds a responsive enterprise layout, persistent light/dark theme,
a data-quality view, calendar-day revenue trends, and acquisition efficiency metrics
(revenue per session and revenue share). The local Streamlit app uses the matching
light palette. Public exports require the canonical deterministic synthetic dataset
and select aggregate columns explicitly. Node regression tests check the exported
snapshot, calculations and tamper detection in CI. The browser does not connect to
PostgreSQL or call any commerce APIs. Google Fonts is optional; system fonts are fallbacks.

## Online demo and local application

**[Open the interactive demo](https://dutuvalentin16-dev.github.io/commerce-intelligence/)** — no account required.
The demo publishes only synthetic reporting aggregates. On every push to main, CI
rebuilds the pipeline and publishes a fresh snapshot only after all validations pass.
The main Python/Streamlit application remains available through the local quickstart.

## Reporting workspace

![Commerce overview: revenue, orders, conversion and acquisition](docs/images/dashboard-overview.png)

The public workspace covers overview, acquisition, category economics, marketing intelligence, data quality and metric definitions.
An enterprise light/dark public interface uses local SVG icons, a collapsible icon rail,
semantic HTML tables and data-driven weekly sparklines.
Charts include hover details and a selectable trend window; channel/category tables can
be exported as CSV. A read-time revenue cross-check compares all four marts with raw
paid-order revenue. The trend window affects its chart only; KPI cards and breakdowns
always cover the full displayed dataset period.

More screenshots: [acquisition](docs/images/dashboard-acquisition.png) ·
[categories](docs/images/dashboard-categories.png) ·
[icon rail](docs/images/dashboard-icon-rail.png).

## Problem and solution

An ecommerce company wants consistent answers to these business questions:

1. What are daily paid-order revenue and average order value (AOV)?
2. Which categories and channels drive recognized revenue?
3. What is conversion rate by acquisition channel, defined as *sessions with at least one paid order / sessions*?
4. How many paying customers placed 2 or more paid orders?
5. Are order revenue totals identical in the channel and daily marts?

The pipeline is intentionally designed to expose **data grain, quality, lineage and revenue semantics**, not just visual charts.

## Architecture

```mermaid
flowchart TD
    A[Synthetic CSV source] --> B[Python COPY ingestion]
    B --> C[(PostgreSQL raw schema)]
    C --> D[dbt staging views]
    D --> S[dbt facts and dimensions]
    S --> E[Order compatibility view]
    E --> F[dbt analytics marts]
    D --> F
    F --> G[Streamlit dashboard]
    C --> H[dbt source tests]
    F --> I[dbt reconciliation tests]
    J[GitHub Actions] --> H
    J --> I
```

- **Source grain:** one row/customer, product, session, order or order item.
- **Transformations:** staging, two facts and two Type 1 dimensions, order compatibility view, daily/channel/category/repeat-customer marts.
- **Checks:** unique and not-null IDs, relational consistency, acceptable statuses, revenue reconciliation and conversion-rate bounds.
- **Idempotence:** full replacement and incremental UPSERT both run atomically; repeating a batch preserves the same data.
- **Limitations:** simple offline batch processing, optional reference API is separate, no scheduling yet, no production secrets handling or end-user authentication.

## Quickstart (Windows, Mac or Linux)

Requires **Docker Desktop**, **Python 3.11+**, a terminal and Git. The shell examples work in Bash / macOS / Linux; Windows users may use PowerShell (virtual-environment activation command differs).

```bash
# 1. Open terminal in project directory
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements-lock.txt

# 2. Start local PostgreSQL at localhost:5434
docker compose up -d --wait postgres

# 3. Create deterministic fake ecommerce data and load it
python -m commerce_pipeline.generate_sample_data
python -m commerce_pipeline.ingest

# 4. Run SQL models AND data tests
dbt build --profiles-dir .
python -m commerce_pipeline.verify_metrics

# 5. See dashboard
streamlit run dashboard/app.py
```

A PostgreSQL container can need several seconds to become healthy; if the ingestion connection fails immediately, check `docker compose ps` and rerun it after the health check reports healthy.

To run Python unit tests:

```bash
python -m pytest -q
```

To also test PostgreSQL ingestion reruns and transactional rollback:

```bash
COMMERCE_INTEGRATION_TESTS=1 python -m pytest -q
```

After generating the default dataset, ingestion and `dbt build`, also verify the
dashboard's four views and that trend controls preserve the full-period KPI values:

```bash
COMMERCE_INTEGRATION_TESTS=1 COMMERCE_DASHBOARD_TESTS=1 python -m pytest -q
```

These integration tests create and drop isolated `commerce_test_*` databases, so the
local database user needs database creation permission (provided by the demo container).
The default test run skips them. Run against the local demo PostgreSQL instance.

`requirements-lock.txt` pins the full environment validated on macOS Apple silicon /
Python 3.11 and validated by Linux CI. The dependency ranges remain in
`requirements*.txt`. Neither Python nor dbt automatically loads `.env`; export custom
`PG*` values in your shell when overriding the documented local defaults.


Stop PostgreSQL with `docker compose down` (preserves its named data volume).

## One-command demo

After installing dependencies and activating Python 3.11:

```bash
make demo       # start database, generate, ingest, build, reconcile, test
make dashboard  # open the reporting workspace on localhost:8501
```

The repository and demo are public. The online demo is a read-only snapshot exported
from verified PostgreSQL/dbt marts, not a live database service. The complete Streamlit
application runs locally using the Docker quickstart.

## Sample data and finance definitions

- Generated with `random.Random(seed)`; deterministic and publicly safe to show.
- **Recognized revenue:** order item quantity × unit price, only where order status is `paid`. Cancelled and refunded orders contribute zero. This is a simplified illustrative rule, **not a complete accounting policy**.
- **Conversion rate:** fraction of sessions with one or more paid orders, NOT paid orders divided by sessions.
- **AOV:** total recognized revenue divided by the number of paid orders.
- **Product margin:** paid product sales minus synthetic product cost; excludes shipping, returns costs, taxes, operational costs, CAC and platform commissions.
- **Repeat customers:** customers with at least 2 paid orders in the generated period.
- Event dates use UTC explicitly to prevent local timezone surprises.

The generator ensures a single order at most per session in its sample data, but the channel SQL uses session-grain pre-aggregation to avoid duplicate-session conversion counts if sources evolve.

## Repository walkthrough

| Folder | Purpose |
|---|---|
| `commerce_pipeline/generate_sample_data.py` | Reproducible synthetic dataset generator |
| `commerce_pipeline/ingest.py` | Transactional CSV → PostgreSQL using COPY |
| `sql/create_raw_tables.sql` | Keys, relationships, checks on source data |
| `models/staging/` | Raw source normalization |
| `models/star/` | Order and order-item facts; current customer/product dimensions |
| `models/intermediate/` | Backward-compatible order view |
| `models/marts/` | Metrics for consumers (daily, category, channel, retention) |
| `tests/` | Python unit tests + dbt reconciliation and grain tests |
| `dashboard/` | Reporting workspace, semantic HTML tables and local SVG primitives |
| `docs/` | Architecture and reproducible demo documentation |
| `.github/workflows/ci.yml` | Automated unit tests and dbt build in CI |

## Current scope and next iteration

The verified system includes: full and incremental ingestion, dimensional models, tested dbt
reporting, independent metric reconciliation, a reporting UI and automated CI. It can
be explored through the public demo and reproduced locally using the documented setup.

The next engineering milestones are persisted run monitoring, a commerce-source API,
Dagster scheduling and anomaly detection. The optional ECB reference connector and
synthetic marketing cohorts are implemented separately from the core dbt marts.

The [walkthrough](docs/demo-guide.md) describes reproducible validation and the modeling decisions.

## Verification approach

Metric contracts, independent source reconciliation, automated tests and CI provide
inspectable evidence of data correctness.

## Security and privacy

Development-only database credentials are committed in Docker Compose for easy local setup; **never reuse them in production**. Do not commit `.env`, real client or employer data, API tokens, or production credentials.

## Incremental batch contract

`python -m commerce_pipeline.ingest --mode incremental --directory PATH` uses the
same five CSV headers as full mode. Unchanged tables may contain only a header.
Customers/products/sessions use primary-key UPSERT. Every included order must carry
its **complete, nonempty current item list**; omitted old lines are deleted only for
that order. Item IDs cannot move between orders. Duplicate batch keys are rejected.
Foreign keys, monetary/quantity checks and order/session consistency fail the entire
transaction. Writers are serialized using table locks. Orders omitted from a batch
remain untouched; cancelled/refunded status updates preserve their history as rows.

Reproduce new orders, updates, item additions/removals and idempotent reruns:

```bash
python -m commerce_pipeline.simulate_incremental
python -m commerce_pipeline.ingest --directory data/incremental/baseline
python -m commerce_pipeline.ingest --mode incremental --directory data/incremental/batch
python -m commerce_pipeline.ingest --mode incremental --directory data/incremental/batch
dbt build --profiles-dir .
python -m commerce_pipeline.verify_metrics --directory data/incremental/expected
# Restore the default dataset for the dashboard regression test / public export:
python -m commerce_pipeline.ingest
dbt build --profiles-dir .
```

The batch source is synthetic. There is no watermark/CDC or out-of-order version
resolution: batches must be applied in source order. Entity deletion is unsupported
apart from item replacement. dbt facts/marts rebuild fully; incremental **ingestion**
does not imply incremental dbt materialization. Dimensions are Type 1 (current values),
so product-cost/category updates restate estimated historical margins/breakdowns.

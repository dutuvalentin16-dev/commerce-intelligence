# Commerce Intelligence v2 — acceptance checklist

## Implemented
- Responsive public dashboard with enterprise color tokens, Inter and JetBrains Mono,
  accessible theme controls, reduced motion support, and dark sidebar.
- Channel revenue per session and revenue share; CSV export uses the same filtered rows.
- Calendar-day trend fills dates without orders with zero revenue; KPI scope stays full-period.
- Seven browser-side reconciliation checks with a dedicated provenance view.
- Public snapshot requires the canonical generated fixture; only named aggregate columns are exported.
- CI runs Node regression tests after exporting the database-backed snapshot.

## Release gates
- Python and dbt workflow passes, including integration tests and snapshot export.
- Review public dashboard in desktop and mobile browsers, both themes; exercise navigation,
  chart windows, search and CSV exports. Confirm no horizontal page overflow.
- Review changed files for sensitive data. Git history and account-level identity metadata
  are separate from application data and should be reviewed independently.
- Update screenshots after visual acceptance; existing README images are from the prior UI.

## Not implemented in this increment
External source integration, multi-touch attribution, ad-spend metrics, scheduling, production
authentication, and full theme parity in Streamlit. The public demo is a read-only snapshot,
not a hosted database-backed application. No real business impact is claimed.

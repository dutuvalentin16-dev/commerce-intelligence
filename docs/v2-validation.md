# Commerce Intelligence v2 — release checklist

- Enterprise public dashboard, light/dark mode, responsive navigation and reduced motion.
- Calendar-day trends, channel efficiency metrics, marketing attribution and cohort view.
- Nine browser-side reconciliation checks, explicit aggregate export allowlist, canonical synthetic fixture.
- Optional ECB reference-data connector with offline parsing tests; no external data enters the public commerce snapshot.
- CI executes Python, dbt, Node and Chromium acceptance tests and generates desktop/mobile screenshots.
- Review workflow results and screenshots before deployment. README images from the previous local dashboard are historical illustrations; current browser screenshots are workflow artifacts.
- Limitations: no production authentication, live commerce API or scheduler, real campaign attribution, or full feature parity in the local Streamlit app. All business metrics are simulated. No actual business outcomes are claimed.

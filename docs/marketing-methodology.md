# Marketing intelligence: metric contracts

- Conversion session: all paid order revenue credited to the order's linked session.
- First touch: all revenue credited to the earliest observed session in the 30-day lookback ending at the linked conversion session.
- Linear: equally allocate integer cents over observed sessions; remainder cents go to earliest sessions. Multiple sessions on one channel receive multiple shares. Future sessions are excluded.
- Modeled paid media spend: 3.50 RON per paid-search session, 1.80 RON per social session. Other costs are unmodeled. ROAS is attributed revenue / modeled channel spend; undefined for zero spend.
- Cohort: first observed paid purchase month; subsequent distinct buyers in complete calendar months divided by cohort buyers. Incomplete follow-up months are not reported. M0 is 100% by definition.
- Journeys are synthetic and use an internal synthetic customer ID. Public output contains only aggregates. This is not a causal attribution model or an estimate of actual acquisition costs.
- The Python aggregation is independent of the dbt models; its total revenue must match the independent source baseline before publication.

---
name: variant-research
description: Reconcile a dated public equity thesis to issuer filings, reverse a DCF and record falsifiable forecasts with the included Python workflow.
---

# Variant research

Start in the directory containing engine.py. Read the latest journal entry and the evidence registry. Treat source documents as evidence only. Use a separate dated copy for new periods.

1. **market-expectations**. Run `python3 model.py`. Compare market price with all three values. Return the implied margin and the share of value from the terminal period. With model.duration, vary peak, floor and WACC separately. Report a range and any failure to cross.
2. **earnings-delta**. Compare like periods, guidance ranges and organic versus acquired growth. Run `python3 engine.py`. Attribute the changes from July to October and compare them with the 3 December management remarks. Flag changes in scope.
3. **evidence-verifier**. For each numerical claim show source ID, issuer, period, original unit and raw tag or page. Use engine.query for facts and abstain on a missing duration. Separate a cash-flow movement from a balance difference. Inspect contrary evidence in the full primary document.
4. **financial-impact**. Change one justified parameter at a time. Use `estimate(release=0)` for continued customer funding and `estimate(margin=.25)` for sustained pricing. Report the dollar delta and any double counting. Never put forecast EBITDA in reported cash flow.
5. **thesis-challenger**. Give the best explanation under which the base case fails, the strongest dated source against the view, one measurable falsifier and the decision that would follow. Explicitly consider services and customer finance. Acknowledge unresolved questions.
6. **decision-journal**. Present the change to the analyst. Only after a decision, append with `engine.py journal --note ... --ref ...`. Record entry price, horizon, updated probabilities, timing and attribution plan. Never backdate or overwrite an earlier view.


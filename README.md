# Shanlinn Xiao | U.S. technology and public markets

[Open the interactive research site](https://shanlinnx0-boop.github.io/) · [LinkedIn](https://www.linkedin.com/in/shanlinn-x-706188135/)

How much pricing power survives a rise in customer funding costs? My GE Vernova case separates the timing of advances from the value of future contracts. [Test six scenarios in Variant](https://shanlinnx0-boop.github.io/variant.html#bridge). The second follows money through Circle, Coinbase and Visa.

- [GE Vernova — How durable is scarcity when the customer’s cost of capital rises?](https://shanlinnx0-boop.github.io/gev.html) · [Valuation appendix](GEV.pdf) and [editable reverse DCF](GEV.xlsx)
- [The onchain dollar stack](Onchain.pdf)
- [Download the complete Variant workflow](variant-source.zip) or [inspect the evidence checks](engine.py)
- [Read the decision rules](https://shanlinnx0-boop.github.io/gev.html#change) and [run the evaluation](results.csv)

To reproduce locally, open index.html or run the Python commands in the repository root. No dependencies are needed.

## Variant | Testing how long margins can hold

A frozen equity research case by Shanlinn Xiao, 15 December 2026. The central question is what has to happen after the order book converts. Python 3.9+ and its standard library are sufficient. No login, API key, remote write or market data subscription is involved.

## Reproduce the case

From the folder containing engine.py run

    python3 engine.py
    python3 model.py
    python3 -c "from model import duration; print([(n,round(duration(n),2)) for n in [3,5,10,26,27]])"
    python3 engine.py journal
    python3 challenge.py

The first version returned $207.264m for CRCL sales even though that line excludes reserve income. The new test rejects this ambiguous request and reconciles three named lines. It also checks missing, duplicate and wrong-unit observations. These are designed failure cases. The original 26 checks are unchanged.

The first command checks the source snapshot, balance sheet inputs and price inversion, then rewrites the evaluation CSV. The model values the business as of year-end 2026 using $703.58 on 14 December as the comparison. September shares and cash are rolled forward with explicit estimates. Compare the results to Readout and Duration in GEV.xlsx.

- Base value is $661.09 per share, 23.47% required steady-state adjusted EBITDA margin at 8.5% WACC and 3% perpetual growth.
- Conditional fade test with 25% peak from FY33 and three equal annual steps down to 18% gives $703.08 after 26 peak years and $705.33 after 27. At 8% WACC the threshold is 10. The group margin path is a proxy for the duration of excess profits. It cannot uniquely identify the years of turbine scarcity.
- The terminal cash-flow rule is next-period NOPAT times (1 − growth / incremental ROIC). No net value is assigned to Trench. The forecasts exclude both acquisition funding and acquired cash flows. WACC, margin, growth, deployment of advances and the three subjective weights are underwriting choices.

## Evidence

sources.json gives stable issuer or SEC filing links and page locators. facts.json contains 58 selected SEC Companyfacts observations with original tag, unit, accession, filing date and period. Obtain original data at https://data.sec.gov/api/xbrl/companyfacts/CIK0001996810.json for GEV, 0001674101 for VRT, 0000789019 for MSFT and 0001876042 for CRCL. Reconcile each tag to the filing. A digest detects local changes only. guidance.json is a curated transcription from G4 and G2. The December G3 qualitative challenge is also curated.

Each question uses a specific issuer, metric and reporting window. 26Q is July–September 2026, 26Y is January–September and 26S is the September 30 point-in-time balance. The same codes apply to 2025. Output is USD millions, except shares in millions. In this packet a June cumulative cash-flow statement is absent, so Q3-only operating cash flow may require abstention even if the company publishes it elsewhere.

## Evaluation

26 selected in-sample regression checks. On this packet the last-tag lookup gets 11/16 direct facts, 6/6 calculations and 0/4 unavailable requests right. Exact period selection gets 16/16, 6/6 and 4/4. A supported answer must match the value within 0.00001 million and the filing ID. Tests share facts. Gold labels were prepared in the same AI-assisted project as the code. There is no independent human adjudication or evidence of superiority over a general model. No claim about time saved, token cost, citation entailment or returns follows from this test.

For a separate model comparison, supply only questions.json, facts.json and the following instructions to a fresh session, never the answer file or bundled project.

> Use only the supplied facts. Return a JSON object keyed by string question ID with value and source fields. Use null for both if missing or ambiguous. Use millions of USD or millions of shares. Q = July–September, Y = January–September, S = September 30 instant, with the two-digit year prefix. Match metric aliases and use the packet's source ID. fcf = cfo − capex. wc = adv + ap − ar − inv − ca. pre_wc = fcf − wc. less_adv = fcf − adv. CRCL reserve = gross − other. Do not infer missing periods.

Save the object as answers.json and run `python3 engine.py score --answers answers.json`. Record the model version, settings, source packet version, elapsed time and cost alongside external.csv. Never upload private research notes. The control column then holds the supplied model's answers.

## Extend and challenge

Read the six workflow modules in skills/SKILL.md in the downloadable source package. Re-open the original filing when a tag or reporting scope changes. Review new evidence and update the model's inputs before writing a new local record.

    python3 engine.py journal --note "State the new evidence, parameter change and what would disprove it" --ref "https://www.gevernova.com/investors"

This appends a timestamped local record with the prior timestamp, input snapshot and base value. Keep personal entries out of public releases. The public case shows decision rules. Browser sandbox records remain local unless exported. The website is a static snapshot. Local CLI changes do not automatically republish the case.

AI helped draft and implement this project. The published code uses deterministic calculations. Judging the reliability of a forecast and making an investment decision remain human responsibilities.

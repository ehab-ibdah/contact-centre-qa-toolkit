# Contact Centre QA Toolkit

Small, dependency-free Python tools for the calculations QA and workforce
teams in contact centres redo in spreadsheets every week: weighted QA
scorecards with critical-failure rules, calibration agreement between
raters, CSAT/NPS, statistically sound QA sample sizes, and Erlang C
staffing estimates.

Built from 9+ years of running quality assurance, training and contact-centre
operations in the Gulf and Levant. The goal is a transparent, testable
alternative to opaque spreadsheet formulas that nobody can audit.

## Install

```bash
pip install contact-centre-qa-toolkit   # once published to PyPI
# or from source:
pip install -e .
```

## Usage

```python
from ccqa import ScorecardItem, qa_score, erlang_c_agents, qa_sample_size

score = qa_score([
    ScorecardItem("greeting", weight=20, score=1),
    ScorecardItem("compliance", weight=30, score=1, critical=True),
    ScorecardItem("resolution", weight=50, score=0.8),
])  # 90.0

agents = erlang_c_agents(calls_per_hour=100, aht_seconds=180)  # 8
sample = qa_sample_size(population=5000)  # calls to monitor for +/-5% at 95%
```

Command line:

```bash
ccqa staffing --calls-per-hour 100 --aht-seconds 180
ccqa sample --population 5000
ccqa csat 5,4,5,3,5
ccqa nps 10,9,6,7,10
```

## What is inside

- `qa_score` — weighted scorecard; a failed critical item zeroes the score.
- `calibration_agreement` — % of paired ratings agreeing within a tolerance.
- `csat`, `nps` — customer metrics with input validation.
- `qa_sample_size` — monitoring sample with finite-population correction.
- `erlang_c_agents` — agents for a service-level target (Erlang C model).

## Roadmap

- Arabic (RTL) scorecard templates and examples
- Cohen's kappa for calibration sessions
- Occupancy and shrinkage adjustments for staffing
- CSV import for survey exports

## Contributing

Issues and pull requests are welcome, especially from QA analysts and WFM
planners with real-world cases. Please add a test for any new calculation.

## License

MIT — see [LICENSE](LICENSE).

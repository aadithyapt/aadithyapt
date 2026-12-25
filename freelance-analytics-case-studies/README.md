# Freelance Analytics Case Studies

I use these six case studies to demonstrate my approach to business intelligence, operational analytics, Excel-ready reporting automation, evidence-based AI workflows and machine learning. All datasets are reproducible **synthetic data**, not confidential client records, actual consulting engagements or promised business results.

## Portfolio projects

| Case study | Business question | Deliverables |
|---|---|---|
| Sales & Profitability | Which regions and periods drive sales and margins? | KPI summary, region and monthly performance exports |
| HR & Attendance | Where do absence and overtime patterns affect workforce availability? | Aggregate departmental KPIs and coverage analysis |
| Inventory & Manufacturing | What needs reorder review, and how effective are production lines? | Reorder report, inventory valuation and weighted OEE |
| Excel Reporting Automation | How can multiple exports become a repeatable management report? | Clean CSV, rejected/duplicate rows, monthly Excel-ready report, audit |
| Verified AI-Assisted Analytics | How can natural-language analysis be grounded in computed values? | Verified Q&A evidence with exact source references and optional LLM prompt export |
| Customer Churn Analysis | How well can a baseline model identify customer churn risk? | Held-out predictions, confusion matrix, model coefficients and test metrics |

## Preview the results

![Sales and profitability dashboard](dashboard_preview.png)

**[Download the interactive dashboard](dashboard.html)** and open it in your browser locally (no external network or server required). Select a case study to explore its computed KPIs, charts and findings.

| Case study | Data-derived dashboard preview |
|---|---|
| Sales & Profitability | [View](dashboard_preview.png) |
| HR & Attendance | [View](preview_hr.png) |
| Inventory & Manufacturing | [View](preview_manufacturing.png) |
| Excel Reporting Automation | [View](preview_automation.png) |
| Verified AI-Assisted Analytics | [View](preview_ai.png) |
| Customer Churn Analysis | [View](preview_churn.png) |

Each preview is generated from the computed project outputs. The interactive HTML includes the same analytical views and a case-study selector. Each case study uses a distinct report layout and visual theme suited to its subject.

## Run from source

Python 3.10+ recommended. From the repository directory:

```bash
python -m pip install -r requirements.txt
python generate_data.py
python analysis.py
python verified_assistant.py "What is gross margin?"
python verified_assistant.py "What is total net revenue?" --export-prompt
```

The source generator deterministically recreates the synthetic data. The analysis script uses pandas and scikit-learn. The HTML dashboard is a snapshot of the generated output; regenerate it with `python build_dashboard.py` after rerunning the analysis.

`analytics.sql` contains SQLite-compatible reference queries for sales, attendance, inventory and OEE. Import the respective CSVs as tables named `sales`, `attendance`, `inventory` and `production`.

## Example outputs from the supplied data

- Sales: INR 12,024,468.08 net revenue, INR 3,463,261.47 gross profit; 28.8% gross margin.
- HR: 80 fictitious employees, 2,400 scheduled shifts, 7.4% absence rate and 1,630 overtime hours.
- Manufacturing: 30 SKUs at or below reorder threshold; 75.3% weighted OEE.
- Automation: 1,206 raw records across 3 exports, 6 rejected or duplicate rows, 1,200 clean records.
- Verified assistant: three precisely computed answers carrying source references.
- Churn: 0.839 ROC-AUC, 78.4% accuracy and 66.3% recall on a held-out synthetic test set (250 customers). No claim of performance on real customers.

## Data and method

All identifiers are fictitious. Currency fields are in INR; rates are proportions unless a column explicitly ends in `_pct`. Dates are synthetic 2026 calendar dates.

| Input file | Grain | Key columns |
|---|---|---|
| sales.csv | 1,200 order lines | order_id, date, region, category, quantity, unit_price_inr, unit_cost_inr, discount_rate |
| attendance.csv | 2,400 employee-day shifts | employee_id, date, department, shift, scheduled_hours, regular_hours, overtime_hours, absent (0/1) |
| inventory.csv | 150 SKU balances | sku, category, opening_units, received_units, consumed_units, reorder_level, unit_cost_inr |
| production.csv | 90 line-day records | date, line, planned_minutes, downtime_minutes, ideal_cycle_minutes, total_units, good_units |
| raw_export_1.csv through raw_export_3.csv | 3 exports | order_id, date, region, quantity, unit_price_inr; intentional duplicates and invalid rows |
| customers.csv | 1,000 customer records | customer_id, tenure_months, orders_last_90d, days_since_last_order, support_tickets, monthly_spend_inr, churned_next_30d |

### Metrics and business use

- Net revenue is quantity × price × (1 − discount). Gross profit subtracts product cost; gross margin is gross profit / net revenue. Overheads and tax are not modeled.
- Absence rate is absent shifts / scheduled shifts; overtime hours are separate. Analyze workforce patterns in aggregate and do not infer individual motives or performance.
- Closing stock is opening + received − consumed. Review reorder when closing units ≤ reorder level. Weighted OEE uses ideal-cycle good minutes / total planned minutes; equal-length and unequal-length days are weighted by planned time.
- The reporting workflow uses gross sales before discounts because raw exports do not contain discounts. Input validation, repeated IDs and the review output guard against double counting. Open the generated CSV in Excel or import it through Power Query for further presentation. The pipeline is Python-based, not a native Excel macro.
- The assistant does not make unsupervised LLM calls. Offline supported questions have computed answers and source references; `--export-prompt` prepares an evidence-only prompt for a separately configured LLM. Human review is required before acting on outputs.
- The churn pipeline excludes customer IDs and the target from model inputs, standardizes features within a training pipeline, and uses a stratified 75/25 split with a fixed seed. Metrics are from the holdout test set at a 0.5 decision threshold. This is a prototype, not a validated production model.

## Next steps for a real engagement

Confirm scope, data definitions, privacy obligations and measurable business objectives; replace synthetic inputs with authorized client data; reconcile KPI outputs independently; and validate reporting assumptions and model behavior with stakeholders.

## Professional links

- [My GitHub](https://github.com/aadithyapt)
- [My LinkedIn](https://www.linkedin.com/in/adithyapt/)

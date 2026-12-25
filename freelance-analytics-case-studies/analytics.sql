-- SQLite-compatible reference queries; import the CSV files with corresponding column names first.
-- Net sales and gross profit by region.
SELECT region, ROUND(SUM(quantity*unit_price_inr*(1-discount_rate)),2) AS net_revenue_inr,
       ROUND(SUM(quantity*unit_price_inr*(1-discount_rate)-quantity*unit_cost_inr),2) AS gross_profit_inr
FROM sales GROUP BY region ORDER BY net_revenue_inr DESC;

-- Aggregate attendance by department, not by individual.
SELECT department, COUNT(*) AS scheduled_shifts,
       ROUND(100.0*SUM(absent)/NULLIF(COUNT(*),0),2) AS absence_rate_pct,
       SUM(overtime_hours) AS overtime_hours
FROM attendance GROUP BY department ORDER BY absence_rate_pct DESC;

-- Inventory with reorder alerts including equality at the reorder threshold.
WITH balances AS (
  SELECT sku, category, opening_units+received_units-consumed_units AS closing_units,
         reorder_level, unit_cost_inr FROM inventory
)
SELECT sku, category, closing_units, reorder_level, closing_units*unit_cost_inr AS closing_value_inr,
       CASE WHEN closing_units<=reorder_level THEN 'Review reorder' ELSE 'Above threshold' END AS status
FROM balances ORDER BY closing_units ASC;

-- Weighted production OEE = ideal cycle time times good output / planned minutes.
SELECT line, ROUND(100.0*SUM(ideal_cycle_minutes*good_units)/NULLIF(SUM(planned_minutes),0),2) AS oee_pct
FROM production GROUP BY line ORDER BY oee_pct DESC;

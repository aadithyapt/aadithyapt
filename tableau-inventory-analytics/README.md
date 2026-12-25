# Inventory and replenishment analytics (Tableau-ready)

I demonstrate a retail inventory monitoring workflow using 150 synthetic SKU records. The analysis highlights ending stock, inventory value and products at or below reorder levels.

![Data-derived interactive dashboard design](dashboard_preview.png)

**[Explore the interactive dashboard](dashboard.html)** — download the HTML file and open it in a browser. Use the filter and Reset button to explore the calculated views offline.

- [Source CSV](inventory.csv)
- [Analyzed CSV with calculated fields](inventory_analysis.csv)
- [Category summaries](category_summary.csv)
- [Tableau calculated fields](calculated_fields.txt)

## Build the dashboard in Tableau

Connect to inventory.csv in Tableau Desktop or Tableau Public, add the calculated fields, and create four worksheets for inventory value by category, reorder count, ending units and SKU count. Place all four on a dashboard and use category as a shared filter. Create KPI text marks using SUM(Ending Units), SUM(Inventory Value), SUM(Reorder Flag) and COUNTD(sku). Compare totals against the category summary.

The preview is data-derived and intended as a layout reference. A native Tableau .twb/.twbx workbook is not included because the Tableau Desktop application is not available for authoring and verification here.

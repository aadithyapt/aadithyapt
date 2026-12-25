"""Checks outputs independently using standard library."""
import csv,json,math
from pathlib import Path
P=Path(__file__).resolve().parent
read=lambda f:list(csv.DictReader((P/f).open()))
r=json.loads((P/'outputs'/'case_study_results.json').read_text())
s=read('data/sales.csv')
revenue=sum(int(x['quantity'])*float(x['unit_price_inr'])*(1-float(x['discount_rate'])) for x in s)
profit=revenue-sum(int(x['quantity'])*float(x['unit_cost_inr']) for x in s)
assert math.isclose(r['sales']['metrics'][0][1],revenue,abs_tol=.01)
assert math.isclose(r['sales']['metrics'][1][1],profit,abs_tol=.01)
a=read('data/attendance.csv')
assert r['hr']['metrics'][1][1]==round(100*sum(int(x['absent']) for x in a)/len(a),1)
i=read('data/inventory.csv')
assert r['manufacturing']['metrics'][0][1]==sum(int(x['opening_units'])+int(x['received_units'])-int(x['consumed_units'])<=int(x['reorder_level']) for x in i)
raw=sum(len(read(f'data/raw_export_{i}.csv')) for i in range(1,4))
clean=read('outputs/cleaned_reporting.csv'); review=read('outputs/reporting_review_rows.csv')
assert raw==len(clean)+len(review)
assert len(clean)==len({x['order_id'] for x in clean})
c=read('outputs/churn_holdout_predictions.csv')
assert len(c)==250
assert math.isclose(r['churn']['metrics'][1][1],round(100*sum(x['actual']==x['predicted'] for x in c)/len(c),1))
assert len(r['ai']['questions'])==3
print('PASS: six case-study outputs validated independently.')

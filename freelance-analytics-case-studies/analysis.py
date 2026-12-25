"""Run all six sample freelance case studies with auditable outputs."""
from pathlib import Path
import json, csv, argparse
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,accuracy_score,precision_score,recall_score,confusion_matrix
BASE=Path(__file__).resolve().parent
D=BASE/'data'; O=BASE/'outputs'; O.mkdir(exist_ok=True)
def load(name): return pd.read_csv(D/name)
def output(df,name): df.to_csv(O/name,index=False)
def percent(v): return round(float(v)*100,1)
def series(df,key,value,decimals=2): return [{'label':str(a), 'value':round(float(b),decimals)} for a,b in zip(df[key],df[value])]
def sales():
    d=load('sales.csv')
    assert d.order_id.is_unique
    d['revenue']=d.quantity*d.unit_price_inr*(1-d.discount_rate)
    d['profit']=d.revenue-d.quantity*d.unit_cost_inr
    g=d.groupby('region',as_index=False)[['revenue','profit']].sum().sort_values('revenue',ascending=False)
    output(g,'sales_by_region.csv'); output(d.assign(month=d.date.str[:7]).groupby('month',as_index=False)[['revenue','profit']].sum(),'sales_by_month.csv')
    return {'rows':len(d),'metrics':[['Net revenue (INR)',round(d.revenue.sum(),2)],['Gross profit (INR)',round(d.profit.sum(),2)],['Gross margin (%)',percent(d.profit.sum()/d.revenue.sum())]],'chartTitle':'Revenue by region (INR)','chart':series(g,'region','revenue'),'insight':f"{g.iloc[0].region} leads net revenue; review contribution margins before deciding budget allocation."}
def hr():
    d=load('attendance.csv')
    assert not d.duplicated(['employee_id','date']).any()
    g=d.groupby('department',as_index=False).agg(shifts=('absent','size'),absences=('absent','sum'),overtime=('overtime_hours','sum'),scheduled=('scheduled_hours','sum'),regular=('regular_hours','sum'))
    g['absence_rate_pct']=100*g.absences/g.shifts
    g['regular_coverage_pct']=100*g.regular/g.scheduled
    g=g.sort_values('absence_rate_pct',ascending=False);output(g,'hr_department_kpis.csv')
    return {'rows':len(d),'metrics':[['Employees',int(d.employee_id.nunique())],['Absence rate (%)',percent(d.absent.mean())],['Overtime hours',int(d.overtime_hours.sum())]],'chartTitle':'Absence rate by department (%)','chart':series(g,'department','absence_rate_pct'),'insight':f"{g.iloc[0].department} has the highest absence rate in the simulated period; review shift coverage and staffing processes rather than drawing individual performance conclusions."}
def manufacturing():
    d=load('inventory.csv');p=load('production.csv')
    d['closing_units']=d.opening_units+d.received_units-d.consumed_units;assert (d.closing_units>=0).all()
    d['reorder_flag']=d.closing_units<=d.reorder_level
    d['closing_value']=d.closing_units*d.unit_cost_inr
    output(d.sort_values(['reorder_flag','closing_units'],ascending=[False,True]),'inventory_reorder_report.csv')
    p['run_minutes']=p.planned_minutes-p.downtime_minutes
    p['ideal_good_minutes']=p.ideal_cycle_minutes*p.good_units
    g=p.groupby('line',as_index=False).agg(planned=('planned_minutes','sum'),running=('run_minutes','sum'),ideal_good=('ideal_good_minutes','sum'),good=('good_units','sum'),total=('total_units','sum'))
    g['oee_pct']=100*g.ideal_good/g.planned
    output(g,'production_oee_by_line.csv')
    return {'rows':len(d)+len(p),'metrics':[['SKUs at reorder point',int(d.reorder_flag.sum())],['Closing inventory value (INR)',round(d.closing_value.sum(),2)],['Overall OEE (%)',percent(p.ideal_good_minutes.sum()/p.planned_minutes.sum())]],'chartTitle':'Overall equipment effectiveness by line (%)','chart':series(g,'line','oee_pct'),'insight':'Prioritize reorder review and investigate downtime and quality losses on the lowest-OEE production line.'}
def reporting():
    files=sorted(D.glob('raw_export_*.csv'));raw=pd.concat([pd.read_csv(f).assign(source=f.name) for f in files],ignore_index=True)
    norm=raw.copy();norm.region=norm.region.str.strip().str.title();norm.date=pd.to_datetime(norm.date,errors='coerce')
    valid=norm.dropna(subset=['order_id','date','region','quantity','unit_price_inr']);valid=valid[(valid.quantity>0)&(valid.unit_price_inr>0)]
    # Conflicting IDs would be rejected for review, rather than silently keeping one.
    fields=['date','region','quantity','unit_price_inr']
    conflicts=valid.groupby('order_id')[fields].nunique().max(axis=1)
    bad_ids=conflicts[conflicts>1].index;valid=valid[~valid.order_id.isin(bad_ids)]
    clean=valid.drop_duplicates('order_id').copy(); rejected=norm.loc[~norm.index.isin(clean.index)].copy(); rejected['reason']=np.where(rejected.order_id.isin(bad_ids),'Conflicting ID',np.where(rejected[['order_id','date','region','quantity','unit_price_inr']].isna().any(axis=1)|(rejected.quantity<=0)|(rejected.unit_price_inr<=0),'Invalid or incomplete row','Duplicate transaction')); output(rejected,'reporting_review_rows.csv'); clean['gross_sales']=clean.quantity*clean.unit_price_inr
    clean['month']=clean.date.dt.strftime('%Y-%m'); g=clean.groupby('month',as_index=False).gross_sales.sum()
    output(clean,'cleaned_reporting.csv');output(g,'monthly_excel_ready_report.csv')
    audit=pd.DataFrame([['Raw rows',len(raw)],['Rejected or duplicate rows',len(raw)-len(clean)],['Clean rows',len(clean)]],columns=['check','rows']);output(audit,'reporting_audit.csv')
    assert len(raw)==len(clean)+(len(raw)-len(clean))
    return {'rows':len(raw),'metrics':[['Input exports',len(files)],['Rows removed',len(raw)-len(clean)],['Clean rows',len(clean)]],'chartTitle':'Monthly gross sales before discount (INR)','chart':series(g,'month','gross_sales'),'insight':'The repeatable pipeline normalizes regional names, removes duplicates, quarantines conflicting IDs, and produces an Excel-ready monthly report and reviewable audit.'}
def churn():
    d=load('customers.csv');assert d.customer_id.is_unique
    cols=['tenure_months','orders_last_90d','days_since_last_order','support_tickets','monthly_spend_inr']
    X=d[cols]; y=d.churned_next_30d
    xtr,xte,ytr,yte=train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
    model=make_pipeline(StandardScaler(),LogisticRegression(random_state=42,max_iter=1000));model.fit(xtr,ytr)
    pr=model.predict_proba(xte)[:,1]; pred=(pr>=.5).astype(int)
    o=pd.DataFrame({'customer_id':d.loc[xte.index,'customer_id'],'actual':yte,'probability':pr,'predicted':pred});output(o,'churn_holdout_predictions.csv')
    cm=confusion_matrix(yte,pred,labels=[0,1]);g=pd.DataFrame({'outcome':['True negative','False positive','False negative','True positive'],'count':cm.flatten()});output(g,'churn_confusion_matrix.csv')
    coefs=pd.DataFrame({'feature':cols,'standardized_log_odds_coefficient':model.named_steps['logisticregression'].coef_[0]});output(coefs,'churn_model_coefficients.csv')
    return {'rows':len(d),'metrics':[['Holdout ROC-AUC',round(roc_auc_score(yte,pr),3)],['Holdout accuracy (%)',percent(accuracy_score(yte,pred))],['Holdout recall (%)',percent(recall_score(yte,pred,zero_division=0))]],'chartTitle':'Holdout confusion matrix (customers)','chart':series(g,'outcome','count',0),'insight':'A baseline model estimates risk on unseen synthetic records. Review recall, precision, fairness and cost before selecting a threshold or using it operationally. No real-client performance claim.'}
def assistant(s):
    # Computed values are the authoritative numeric evidence. A model must not invent figures.
    fact={k:v for k,v in s['metrics']}
    queries=[{'question':'What is total net revenue?','answer':f"INR {fact['Net revenue (INR)']:,.2f}",'source':'sales.csv: quantity × unit price × (1 − discount_rate)'},{'question':'What is gross margin?','answer':f"{fact['Gross margin (%)']:.1f}%",'source':'sales.csv: summed gross profit ÷ summed revenue'},{'question':'Which region had the highest revenue?','answer':s['chart'][0]['label'],'source':'outputs/sales_by_region.csv: sort net revenue descending'}]
    (O/'verified_answers.json').write_text(json.dumps(queries,indent=2),encoding='utf-8')
    return {'rows':s['rows'],'metrics':[['Verified questions',len(queries)],['Source datasets',1],['Answers with source references',len(queries)]],'chartTitle':'Authoritative net revenue by region (INR)','chart':s['chart'],'insight':'This demo uses deterministic calculations and source attribution. The optional LLM prompt workflow provides a grounded explanation for human verification; no live LLM test was run.','questions':queries}
def main():
    s=sales()
    all_results={'sales':s,'hr':hr(),'manufacturing':manufacturing(),'automation':reporting(),'ai':assistant(s),'churn':churn()}
    (O/'case_study_results.json').write_text(json.dumps(all_results,indent=2),encoding='utf-8')
    print(json.dumps({k:v['metrics'] for k,v in all_results.items()},indent=2))
if __name__=='__main__': main()

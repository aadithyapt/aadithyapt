"""Build the offline case-study dashboard from the existing computed outputs."""
from pathlib import Path
import json,csv
from collections import defaultdict
P=Path(__file__).resolve().parent
O=P/'outputs'
def rows(name):
    with (O/name).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def series(name,key,value):return [[r[key],float(r[value])] for r in rows(name)]
def chart(title,subtitle,kind,values,fmt='number',**kwargs):return dict(title=title,subtitle=subtitle,kind=kind,values=values,format=fmt,**kwargs)
def m(title,value,fmt='number',note=''):return [title,value,fmt,note]
R=json.loads((O/'case_study_results.json').read_text())
titles={'sales':'Sales & profitability','hr':'HR & attendance','manufacturing':'Inventory & manufacturing','automation':'Excel reporting automation','ai':'Verified AI-assisted analytics','churn':'Customer churn analysis'}
views={}
for key,data in R.items():
    kpis=[]
    for label,value in data['metrics']:
        fmt='money' if '(INR)' in label else 'pct' if '(%)' in label else 'three' if 'ROC-AUC' in label else 'number'
        kpis.append(m(label.replace(' (INR)','').replace(' (%)',''),value,fmt))
    kpis.append(m('Source records',data['rows'],'number','Synthetic dataset'))
    main=[[r['label'],r['value']] for r in data['chart']]
    fmt='money' if '(INR)' in data['chartTitle'] else 'pct' if '(%)' in data['chartTitle'] else 'number'
    findings=[['Business interpretation',data['insight']]]
    if key=='sales':
        r=rows('sales_by_region.csv')
        charts=[chart('Monthly net revenue','INR · period trend','line',series('sales_by_month.csv','month','revenue'),'money'),chart('Net revenue by region','INR · contribution','bars',main,'money'),chart('Gross margin by region','Profit / revenue · percentage','columns',[[x['region'],100*float(x['profit'])/float(x['revenue'])] for x in r],'pct',max=100)]
        findings.append(['Margin context','Regional contribution and margin should be evaluated together.'])
    elif key=='hr':
        charts=[chart('Absence rate by department','Percent of scheduled shifts','columns',main,'pct',max=15),chart('Overtime by department','Hours · reported overtime','bars',series('hr_department_kpis.csv','department','overtime')),chart('Regular-hours coverage','Regular / scheduled hours (%)','columns',series('hr_department_kpis.csv','department','regular_coverage_pct'),'pct',max=100)]
        findings.append(['Workforce planning','Compare coverage and overtime before assessing staffing needs.'])
    elif key=='manufacturing':
        rr=defaultdict(int)
        for row in rows('inventory_reorder_report.csv'):
            if row['reorder_flag'].lower()=='true':rr[row['category']]+=1
        total=defaultdict(float)
        for row in rows('inventory_reorder_report.csv'):total[row['category']]+=float(row['closing_value'])
        charts=[chart('OEE by production line','Weighted equipment effectiveness','columns',main,'pct',max=100),chart('SKUs for reorder review','Count by category','bars',sorted(rr.items(),key=lambda x:-x[1])),chart('Closing inventory value','INR · by category','bars',sorted(total.items(),key=lambda x:-x[1]),'money')]
        findings.append(['Stock context','Reorder flags are determined by closing stock and the defined reorder level.'])
    elif key=='automation':
        clean=data['metrics'][2][1];removed=data['metrics'][1][1]
        charts=[chart('Monthly gross sales','INR · before discount','line',[[x[0][-2:],x[1]] for x in main],'money'),chart('Pipeline quality','Audited input rows','donut',[['Accepted',clean],['Removed / review',removed]],center='Rows'),chart('Input and output counts','Pipeline reconciliation','columns',[['Raw',data['rows']],['Clean',clean],['Removed',removed]])]
        findings.append(['Audit reconciliation',f'{clean:,} accepted + {removed:,} removed / review rows = {data["rows"]:,} input rows.'])
    elif key=='ai':
        charts=[chart('Verified net revenue by region','INR · deterministic calculation','columns',main,'money'),chart('Gross profit by region','INR · same authoritative source','bars',series('sales_by_region.csv','region','profit'),'money'),chart('Monthly net revenue','INR · corroborating trend','line',series('sales_by_month.csv','month','revenue'),'money')]
    else:
        val=dict(main);tn,fp,fn,tp=[val[x] for x in ['True negative','False positive','False negative','True positive']]
        charts=[chart('Holdout confusion matrix','Customers · actual vs predicted','columns',main),chart('Holdout predictions','Classification counts','donut',[['Correct',tn+tp],['Incorrect',fp+fn]],center='Customers'),chart('Classification rates','Percent · holdout dataset','bars',[['Precision',100*tp/(tp+fp)],['Recall',100*tp/(tp+fn)],['Specificity',100*tn/(tn+fp)]],'pct',max=100)]
        findings.append(['Threshold trade-off',f'{int(fn)} false negatives and {int(fp)} false positives in the holdout sample.'])
    views[titles[key]]=dict(title=titles[key],subtitle='Business analytics case study · Synthetic reproducible data',kpis=kpis,charts=charts,findings=findings,qa=data.get('questions',[]),method='Metrics calculated from the project outputs; independent demonstration, not client results.')
cfg=dict(title='Freelance analytics case studies',subtitle='Business analytics demonstration',tech='ANALYTICS CASE STUDIES',filter='Case study',source='Source: outputs/ · Reproducible synthetic case studies',method='',aliases=titles,views=views)
(P/'dashboard.html').write_text((P/'dashboard_template.html').read_text().replace('__DATA__',json.dumps(cfg,ensure_ascii=False,allow_nan=False).replace('</','<\\/')),encoding='utf-8')

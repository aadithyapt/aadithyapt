"""Reproducible synthetic data. No real employee or customer data."""
from pathlib import Path
import csv, random, math
from datetime import date,timedelta
R=random.Random(2027)
BASE=Path(__file__).resolve().parent
D=BASE/'data'; D.mkdir(exist_ok=True)
def write(name,fields,rows):
    with (D/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(rows)
def dt(i): return (date(2026,1,1)+timedelta(days=i)).isoformat()
regions=['North','South','East','West']; cats=['Electronics','Home','Office','Accessories']
sales=[]
for i in range(1200):
    cat=R.choice(cats);region=R.choice(regions);n=R.randint(1,8)
    unit=round(R.uniform(250,4500),2);cost=round(unit*R.uniform(.47,.83),2);discount=R.choice([0,.05,.10,.15])
    sales.append([f'S{i:05}',dt(R.randrange(180)),region,cat,n,unit,cost,discount])
write('sales.csv',['order_id','date','region','category','quantity','unit_price_inr','unit_cost_inr','discount_rate'],sales)
attendance=[]
depts=['Sales','Operations','Finance','Support']
employee_departments={e:R.choice(depts) for e in range(1,81)}
for day in range(30):
    for e,dept in employee_departments.items():
        shift='Day' if e%3 else 'Evening';absent=R.random()<(0.12 if dept=='Operations' else .06)
        planned=8;regular=0 if absent else R.choice([7,8,8,8]);ot=0 if absent else R.choice([0,0,1,2])
        attendance.append([f'E{e:03}',dt(day),dept,shift,planned,regular,ot,int(absent)])
write('attendance.csv',['employee_id','date','department','shift','scheduled_hours','regular_hours','overtime_hours','absent'],attendance)
inventory=[]
for i in range(150):
    sku=f'SKU{i+1:03}';category=R.choice(cats);opening=R.randrange(20,180);reorder=R.randrange(15,40);cost=round(R.uniform(70,2500),2)
    received=R.randrange(0,70);consumed=R.randrange(0,opening+received+1);closing=opening+received-consumed
    inventory.append([sku,category,opening,received,consumed,reorder,cost])
write('inventory.csv',['sku','category','opening_units','received_units','consumed_units','reorder_level','unit_cost_inr'],inventory)
prod=[]
for day in range(30):
    for line in ['Line A','Line B','Line C']:
        planned=480;down=R.randrange(10,100);ideal=2;total=R.randrange(int((planned-down)*.38),int((planned-down)/ideal)+1);rejects=R.randrange(0,max(2,int(total*.10)));good=total-rejects
        prod.append([dt(day),line,planned,down,ideal,total,good])
write('production.csv',['date','line','planned_minutes','downtime_minutes','ideal_cycle_minutes','total_units','good_units'],prod)
# Raw exports: multiple formats, intentional repeated transactions and incomplete entries.
for k,rows in enumerate([sales[:400],sales[400:800],sales[800:]]):
    raw=[[r[0],r[1],r[2].upper() if k==1 else r[2],r[4],r[5]] for r in rows]
    raw.append(raw[0]); raw.append([f'BAD{k}',rows[0][1],'',3,25])
    write(f'raw_export_{k+1}.csv',['order_id','date','region','quantity','unit_price_inr'],raw)
# Synthetic churn outcomes, with noise rather than copying a deterministic rule.
customers=[]
for i in range(1000):
    tenure=R.randint(1,60);orders=R.randint(1,20);days=R.randint(0,180);tickets=R.randint(0,9);spend=round(R.uniform(300,14000),2)
    z=-1.3-.045*tenure-.07*orders+.022*days+.18*tickets-.000025*spend
    churn=int(R.random()<1/(1+math.exp(-z)))
    customers.append([f'C{i:04}',tenure,orders,days,tickets,spend,churn])
write('customers.csv',['customer_id','tenure_months','orders_last_90d','days_since_last_order','support_tickets','monthly_spend_inr','churned_next_30d'],customers)
print('Generated 6 case-study inputs (including three raw reporting exports).')

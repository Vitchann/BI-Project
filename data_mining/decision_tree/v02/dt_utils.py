from pathlib import Path
import json
from decimal import Decimal
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier, plot_tree, export_text
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score, classification_report,
 confusion_matrix, average_precision_score, precision_score, recall_score, precision_recall_curve, ConfusionMatrixDisplay)
from joblib import dump, load
DIR=Path(__file__).resolve().parent
ROOT=next(p for p in DIR.parents if (p/'data'/'processed').is_dir())
DATA=DIR/'dataset'; RESULTS=DIR/'results'; MODELS=DIR/'models'
for p in [DATA,RESULTS,MODELS]: p.mkdir(exist_ok=True)
SEED=42
CAT=['customer_state','main_seller_state','main_product_category']
BASE_NUM=['purchase_month','purchase_day_of_week','purchase_hour','is_weekend','total_price','total_freight','freight_ratio','item_count','seller_count','product_count','category_count','estimated_delivery_days','same_state']
BASE=BASE_NUM+CAT
GROUPS={'seller':'main_seller_id','category':'main_product_category','route':'route','customer_state':'customer_state','global':'global_group'}
HIST=[f'{g}_{m}' for g in GROUPS for m in ['known_count','late_rate','avg_delivery_days','late_rate_30d']]
EXTRA=HIST+['seller_orders_last_7_days','seller_orders_last_30_days','seller_orders_last_90_days','is_peak_season','purchase_day','price_per_item','freight_per_item','is_interstate']
ENHANCED=BASE+EXTRA
LABELS={'binary':[0,1],'multi':[0,1,2,3]}
NAMES={'binary':['On time','Late'],'multi':['On time','Slight delay','Moderate delay','Severe delay']}
def prepare():
    s=pd.read_csv(ROOT/'data/processed/olist_prepared.csv',sep=';',encoding='utf-8-sig',dtype={'price':str,'freight_value':str})
    assert len(s)==112650 and s.order_id.nunique()==98666 and not s.duplicated(['order_id','order_item_id']).any()
    for c,expected in [('price','13591643.70'),('freight_value','2251909.54')]:
        v=s[c].map(lambda x:Decimal(x.replace('.','').replace(',','.')) if ',' in x else Decimal(x))
        assert sum(v)==Decimal(expected); s[c]=v.astype(float)
    cols=['order_purchase_timestamp','order_delivered_customer_date','order_estimated_delivery_date']
    for c in cols:s[c]=pd.to_datetime(s[c],format='mixed',errors='raise')
    for c in cols+['order_status','customer_state']:
        assert s.groupby('order_id')[c].nunique(dropna=False).max()==1,c
    a=s.groupby('order_id',as_index=False).agg(purchase_timestamp=(cols[0],'first'),actual_delivery=(cols[1],'first'),estimated_delivery=(cols[2],'first'),status=('order_status','first'),customer_state=('customer_state','first'),total_price=('price','sum'),total_freight=('freight_value','sum'),item_count=('order_item_id','size'),seller_count=('seller_id','nunique'),product_count=('product_id','nunique'),category_count=('product_category_name_english','nunique'))
    rep=s.sort_values(['order_id','price','order_item_id'],ascending=[True,False,True]).drop_duplicates('order_id')
    a=a.merge(rep[['order_id','seller_id','seller_state','product_category_name_english']].rename(columns={'seller_id':'main_seller_id','seller_state':'main_seller_state','product_category_name_english':'main_product_category'}),on='order_id',validate='one_to_one')
    t=a.purchase_timestamp
    a['purchase_month']=t.dt.month;a['purchase_day_of_week']=t.dt.dayofweek;a['purchase_hour']=t.dt.hour;a['is_weekend']=(t.dt.dayofweek>=5).astype(int)
    a['freight_ratio']=a.total_freight/a.total_price.replace(0,np.nan)
    a['estimated_delivery_days']=(a.estimated_delivery.dt.normalize()-t.dt.normalize()).dt.days
    a['same_state']=np.where(a.customer_state.notna()&a.main_seller_state.notna(),(a.customer_state==a.main_seller_state).astype(int),np.nan)
    a['delay_days']=(a.actual_delivery.dt.normalize()-a.estimated_delivery.dt.normalize()).dt.days
    a['delivery_days']=(a.actual_delivery.dt.normalize()-t.dt.normalize()).dt.days
    a['eligible']=(a.status=='delivered')&a.actual_delivery.notna()&a.estimated_delivery.notna()&t.notna()
    a['delay_severity']=np.select([a.delay_days<=0,a.delay_days.between(1,3),a.delay_days.between(4,7),a.delay_days>=8],[0,1,2,3],default=-1)
    a['late']=np.where(a.eligible,(a.delay_days>0).astype(int),-1)
    assert a.eligible.sum()==96470 and (a.loc[a.eligible,'late']==1).sum()==6534
    return a.sort_values('purchase_timestamp').reset_index(drop=True)
def history(a):
    a=a.copy()
    a['route']=a.main_seller_state.fillna('Unknown')+'_'+a.customer_state.fillna('Unknown')
    a['global_group']='all'
    for k in GROUPS.values(): a[k]=a[k].fillna('Unknown')
    # Outcome is available only strictly after actual delivery; exclude impossible inverted timestamps from historical pool.
    known=a[a.eligible & (a.actual_delivery>=a.purchase_timestamp)].copy()
    for prefix,key in GROUPS.items():
        groups=known.groupby(key).indices
        out=np.full((len(a),4),np.nan); out[:,0]=0
        for value,idx in a.groupby(key).indices.items():
            pos=groups.get(value)
            if pos is None: continue
            h=known.iloc[pos].sort_values('actual_delivery')
            times=h.actual_delivery.to_numpy(dtype='datetime64[ns]')
            t=a.iloc[idx].purchase_timestamp.to_numpy(dtype='datetime64[ns]')
            n=np.searchsorted(times,t,side='left')
            lo=np.searchsorted(times,t-np.timedelta64(30,'D'),side='left')
            late=np.r_[0,np.cumsum(h.late.to_numpy())]; days=np.r_[0,np.cumsum(h.delivery_days.to_numpy())]
            out[idx,0]=n
            out[idx,1]=np.divide(late[n],n,out=np.full(len(n),np.nan),where=n>0)
            out[idx,2]=np.divide(days[n],n,out=np.full(len(n),np.nan),where=n>0)
            out[idx,3]=np.divide(late[n]-late[lo],n-lo,out=np.full(len(n),np.nan),where=n>lo)
            assert np.all(times[n[n>0]-1]<t[n>0])
        for i,m in enumerate(['known_count','late_rate','avg_delivery_days','late_rate_30d']): a[f'{prefix}_{m}']=out[:,i]
    for days in [7,30,90]:
        counts=np.zeros(len(a),int)
        for _,idx in a.groupby('main_seller_id').indices.items():
            t=a.iloc[idx].purchase_timestamp.to_numpy(dtype='datetime64[ns]'); ts=np.sort(t)
            counts[idx]=np.searchsorted(ts,t,'left')-np.searchsorted(ts,t-np.timedelta64(days,'D'),'left')
        a[f'seller_orders_last_{days}_days']=counts
    a['is_peak_season']=a.purchase_month.isin([11,12]).astype(int)
    a['purchase_day']=a.purchase_timestamp.dt.day
    a['price_per_item']=a.total_price/a.item_count
    a['freight_per_item']=a.total_freight/a.item_count
    a['is_interstate']=1-a.same_state
    # same_state and is_interstate are redundant: omit same_state from enhanced in model (see FEATURES)
    return a.loc[a.eligible].copy()
ENHANCED=[x for x in ENHANCED if x!='same_state']
def read_data():
    return pd.read_csv(DATA/'02_enhanced_orders.csv',parse_dates=['purchase_timestamp','actual_delivery','estimated_delivery'])
def split(d):
    t=d.purchase_timestamp; a=d.actual_delivery
    train=d[(t<'2017-12-01')&(a<'2018-01-01')]
    val=d[(t>='2018-01-01')&(t<'2018-03-01')&(a<'2018-06-01')]
    final=d[(t<'2018-05-01')&(a<'2018-06-01')]
    test=d[t>='2018-06-01']
    assert [len(x) for x in [train,val,final,test]]==[37865,13619,71023,18603]
    assert set(train.order_id).isdisjoint(val.order_id) and set(final.order_id).isdisjoint(test.order_id)
    return train,val,final,test
def target(task):return 'late' if task=='binary' else 'delay_severity'
def features(kind):return BASE if kind=='base' else ENHANCED
def fit(d,task,cfg):
    f=features(cfg['features']); cats=[x for x in f if x in CAT]; nums=[x for x in f if x not in CAT]
    prep=ColumnTransformer([('num',SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True),nums),('cat',Pipeline([('imp',SimpleImputer(strategy='constant',fill_value='Unknown')),('onehot',OneHotEncoder(handle_unknown='ignore'))]),cats)])
    opts={k:v for k,v in cfg.items() if k not in ['features','name','dummy','sample']}
    mode=cfg.get('sample')
    if mode:
        counts=d[target(task)].value_counts(); rng=np.random.default_rng(SEED); samples=[]
        for k,g in d.groupby(target(task)):
            n=len(g)
            if mode=='under' and k==0:n=min(n,4*int(counts.drop(0).max()))
            if mode=='over' and k!=0:n=max(n,int(counts[0]//4))
            samples.append(g.iloc[rng.choice(len(g),n,replace=n>len(g))])
        d=pd.concat(samples).sample(frac=1,random_state=SEED)
    model=DummyClassifier(strategy='most_frequent') if cfg.get('dummy') else DecisionTreeClassifier(random_state=SEED,**opts)
    p=Pipeline([('prep',prep),('model',model)])
    p.fit(d[f],d[target(task)])
    return p
def predict(p,d,task,cfg,threshold=.5):
    X=d[features(cfg['features'])]
    prob=p.predict_proba(X)
    pred=(prob[:,1]>=threshold).astype(int) if task=='binary' else p.predict(X)
    return pred,prob
def score(d,task,pred,prob):
    y=d[target(task)]
    r={'accuracy':accuracy_score(y,pred),'macro_f1':f1_score(y,pred,average='macro',zero_division=0),'balanced_accuracy':balanced_accuracy_score(y,pred)}
    if task=='binary':
        r.update(pr_auc=average_precision_score(y,prob[:,1]),late_precision=precision_score(y,pred,zero_division=0),late_recall=recall_score(y,pred,zero_division=0))
    else:r.update(severe_recall=recall_score(y,pred,labels=[3],average='macro',zero_division=0))
    return r
def baseline_configs():
    return [{'name':'dummy','features':'base','dummy':True}]+[{'name':f'{f}_{w}','features':f,'max_depth':6,'min_samples_leaf':30,'class_weight':None if w=='plain' else 'balanced'} for f in ['base','enhanced'] for w in ['plain','balanced']]
def threshold_choice(p,d,cfg):
    candidates=np.arange(.05,.96,.05)
    scores=[]
    pr=p.predict_proba(d[features(cfg['features'])])[:,1]
    for t in candidates:
        pred=(pr>=t).astype(int)
        # equally weight monthly validation performance; avoid using holdout
        mon=d.purchase_timestamp.dt.month
        m=np.mean([f1_score(d.loc[mon==mo,'late'],pred[mon.to_numpy()==mo],average='macro',zero_division=0) for mo in sorted(mon.unique())])
        scores.append((m,-abs(t-.5),t))
    return float(max(scores)[2])
def assess(p,d,task,cfg,t):
    pred,prob=predict(p,d,task,cfg,t); r=score(d,task,pred,prob)
    mon=d.purchase_timestamp.dt.month
    r['monthly_macro_f1']=float(np.mean([f1_score(d.loc[mon==mo,target(task)],pred[mon.to_numpy()==mo],average='macro',zero_division=0) for mo in sorted(mon.unique())]))
    return r
def experiment(task,configs,tune_threshold=False):
    d=read_data(); train,val,_,_=split(d); rows=[]
    for cfg in configs:
        p=fit(train,task,cfg)
        t=threshold_choice(p,val,cfg) if task=='binary' and tune_threshold and not cfg.get('dummy') else .5
        rows.append({'name':cfg['name'],'features':cfg['features'],'threshold':t,**assess(p,val,task,cfg,t)})
    return pd.DataFrame(rows)

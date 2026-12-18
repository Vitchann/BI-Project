
from pathlib import Path
import json
from decimal import Decimal
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, classification_report, confusion_matrix
from joblib import dump, load

DIR = Path(__file__).resolve().parent
ROOT = DIR.parent.parent
DATA = DIR / 'dataset'
RESULTS = DIR / 'results'
MODELS = DIR / 'models'
for folder in (DATA, RESULTS, MODELS):
    folder.mkdir(exist_ok=True)
SEED = 42
LABELS = [0,1,2,3]
NAMES = ['On time','Slight delay','Moderate delay','Severe delay']
CAT = ['customer_state','main_seller_state','main_product_category']
NUM = ['purchase_month','purchase_day_of_week','purchase_hour','is_weekend',
       'total_price','total_freight','freight_ratio','item_count','seller_count',
       'product_count','category_count','estimated_delivery_days','same_state']
FEATURES = NUM + CAT
TARGET = 'delay_severity'
VAL_START = pd.Timestamp('2018-01-01')
VAL_END = pd.Timestamp('2018-03-01')
TEST_START = pd.Timestamp('2018-06-01')
MATURITY = pd.Timedelta(days=31)
BASES = {
    'E01_dummy': {'kind':'dummy'},
    'E02_default': {'kind':'tree'},
    'E03_balanced': {'kind':'tree','class_weight':'balanced','max_depth':6,'min_samples_leaf':30},
    'E04_under': {'kind':'tree','sampling':'under','max_depth':6,'min_samples_leaf':30},
    'E05_over': {'kind':'tree','sampling':'over','max_depth':6,'min_samples_leaf':30},
}

def read_data():
    return pd.read_csv(DATA/'delivery_delay_severity_dataset.csv',
                       parse_dates=['purchase_timestamp','actual_delivery','estimated_delivery'])

def split_data(d):
    t=d.purchase_timestamp; a=d.actual_delivery
    train=d[(t<VAL_START-MATURITY)&(a<VAL_START)].copy()
    val=d[(t>=VAL_START)&(t<VAL_END)&(a<TEST_START)].copy()
    final=d[(t<TEST_START-MATURITY)&(a<TEST_START)].copy()
    test=d[t>=TEST_START].copy()
    assert train.order_id.is_unique and val.order_id.is_unique and test.order_id.is_unique
    assert set(train.order_id).isdisjoint(val.order_id)
    assert set(final.order_id).isdisjoint(test.order_id)
    assert train.actual_delivery.max()<VAL_START and final.actual_delivery.max()<TEST_START
    assert all(set(z[TARGET])==set(LABELS) for z in [train,val,final,test])
    return train,val,final,test

def preprocessing():
    return ColumnTransformer([
      ('num', SimpleImputer(strategy='median',add_indicator=True),NUM),
      ('cat',Pipeline([('fill',SimpleImputer(strategy='constant',fill_value='Unknown')),
                       ('encode',OneHotEncoder(handle_unknown='ignore'))]),CAT)
    ])

def resample(d, mode):
    if mode is None: return d
    rng=np.random.default_rng(SEED); selected=[]
    counts=d[TARGET].value_counts()
    # Cân bằng một phần, không dùng dữ liệu validation/test.
    for k in LABELS:
        g=d[d[TARGET]==k]
        if mode=='under':
            n=min(len(g), int(4*counts.drop(0).max())) if k==0 else len(g)
        elif mode=='over':
            n=len(g) if k==0 else max(len(g),int(counts[0]//4))
        else: raise ValueError(mode)
        selected.append(g.iloc[rng.choice(len(g),size=n,replace=n>len(g))])
    return pd.concat(selected).sample(frac=1,random_state=SEED)

def fit_model(d, config):
    cfg=dict(config); kind=cfg.pop('kind'); mode=cfg.pop('sampling',None)
    sample=resample(d,mode)
    model=DummyClassifier(strategy='most_frequent') if kind=='dummy' else DecisionTreeClassifier(random_state=SEED,**cfg)
    pipe=Pipeline([('prep',preprocessing()),('model',model)])
    pipe.fit(sample[FEATURES],sample[TARGET])
    return pipe

def metrics(y,p):
    report=classification_report(y,p,labels=LABELS,output_dict=True,zero_division=0)
    return {'accuracy':accuracy_score(y,p),'balanced_accuracy':balanced_accuracy_score(y,p),
            'macro_f1':f1_score(y,p,labels=LABELS,average='macro',zero_division=0),
            'severe_recall':report['3']['recall'],'severe_f1':report['3']['f1-score']}

def evaluate(pipe,d):
    p=pipe.predict(d[FEATURES])
    return metrics(d[TARGET],p)

def split_summary(groups):
    return pd.DataFrame([{'split':name,'orders':len(d),'first_purchase':d.purchase_timestamp.min(),
                           'last_purchase':d.purchase_timestamp.max(),
                           **{NAMES[i]:int((d[TARGET]==i).sum()) for i in LABELS}}
                         for name,d in groups.items()])

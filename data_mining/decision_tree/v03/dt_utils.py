"""Hàm dùng chung cho Decision Tree V03 (Olist — dự đoán giao trễ).

Nguyên tắc: mọi đặc trưng lịch sử chỉ dùng sự kiện xảy ra TRƯỚC thời điểm mua;
mọi bước fit (impute, encode, chọn feature, lấy mẫu lại) chỉ thấy dữ liệu huấn luyện của fold.
"""
from pathlib import Path
from decimal import Decimal
import hashlib
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from joblib import Parallel, delayed, dump, load
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.feature_selection import mutual_info_classif
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.metrics import (accuracy_score, average_precision_score, balanced_accuracy_score,
                             classification_report, confusion_matrix, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

SEED = 42
DIR = Path(__file__).resolve().parent
ROOT = next(p for p in DIR.parents if (p / 'data' / 'processed').is_dir())
SOURCE = ROOT / 'data' / 'processed' / 'olist_prepared.csv'
DATA, MODELS, RESULTS = DIR / 'dataset', DIR / 'models', DIR / 'results'
for _folder in (DATA, MODELS, RESULTS):
    _folder.mkdir(exist_ok=True)

DAY = pd.Timedelta(days=1)
TEST_START = pd.Timestamp('2018-06-01')      # giữ nguyên mốc V01/V02
ROLLING_DAYS = 180                           # độ dài cửa sổ huấn luyện trượt
FOLD_STARTS = list(pd.date_range('2017-09-01', '2018-04-01', freq='MS'))
SMOOTHING = 20                               # số đơn "ảo" kéo tỷ lệ nhóm về mức toàn sàn
WINDOWS = (30, 60, 90)
SLOW_DAYS = 10
TASKS = ('binary', 'multi')
TARGET = {'binary': 'late', 'multi': 'delay_severity'}
LABELS = {'binary': [0, 1], 'multi': [0, 1, 2, 3]}
NAMES = {'binary': ['On time', 'Late'],
         'multi': ['On time', 'Slight delay', 'Moderate delay', 'Severe delay']}

# ---------------------------------------------------------------- 1. Dữ liệu
DATE_COLUMNS = ['purchase_timestamp', 'actual_delivery', 'estimated_delivery']


def load_source():
    """Đọc CSV nguồn và đối chiếu số dòng, khóa, tổng tiền đã nghiệm thu."""
    s = pd.read_csv(SOURCE, sep=';', encoding='utf-8-sig', dtype={'price': str, 'freight_value': str})
    assert len(s) == 112650 and s.order_id.nunique() == 98666
    assert not s.duplicated(['order_id', 'order_item_id']).any()
    for col, expected in [('price', '13591643.70'), ('freight_value', '2251909.54')]:
        money = s[col].map(lambda x: Decimal(x.replace('.', '').replace(',', '.')) if ',' in x else Decimal(x))
        assert sum(money) == Decimal(expected), col
        s[col] = money.astype(float)
    for col in ['order_purchase_timestamp', 'order_delivered_customer_date', 'order_estimated_delivery_date']:
        s[col] = pd.to_datetime(s[col], format='mixed', errors='raise')
    return s


def build_orders(s):
    """Gộp về một dòng/đơn. Mặt hàng đắt nhất đại diện seller và category (giống V01/V02)."""
    o = s.groupby('order_id', as_index=False).agg(
        purchase_timestamp=('order_purchase_timestamp', 'first'),
        actual_delivery=('order_delivered_customer_date', 'first'),
        estimated_delivery=('order_estimated_delivery_date', 'first'),
        order_status=('order_status', 'first'),
        customer_state=('customer_state', 'first'), customer_city=('customer_city', 'first'),
        total_price=('price', 'sum'), total_freight=('freight_value', 'sum'),
        item_count=('order_item_id', 'size'), seller_count=('seller_id', 'nunique'),
        product_count=('product_id', 'nunique'), category_count=('product_category_name_english', 'nunique'))
    top = s.sort_values(['order_id', 'price', 'order_item_id'], ascending=[True, False, True]).drop_duplicates('order_id')
    top = top[['order_id', 'seller_id', 'seller_state', 'seller_city', 'product_category_name_english']]
    top.columns = ['order_id', 'main_seller_id', 'main_seller_state', 'main_seller_city', 'main_product_category']
    o = o.merge(top, on='order_id', validate='one_to_one')
    o['delay_days'] = (o.actual_delivery.dt.normalize() - o.estimated_delivery.dt.normalize()).dt.days
    o['eligible'] = (o.order_status == 'delivered') & o.actual_delivery.notna() & o.estimated_delivery.notna()
    o['late'] = np.where(o.eligible, (o.delay_days > 0).astype(int), -1)
    o['delay_severity'] = np.where(o.eligible, np.select(
        [o.delay_days <= 0, o.delay_days <= 3, o.delay_days <= 7, o.delay_days >= 8], [0, 1, 2, 3], -1), -1)
    return o.sort_values(['purchase_timestamp', 'order_id']).reset_index(drop=True)


# ---------------------------------------------------------------- 2. Đặc trưng point-in-time
ORDER_FEATURES = ['purchase_day_of_week', 'purchase_hour', 'purchase_day', 'total_price', 'total_freight',
                  'freight_ratio', 'freight_per_item', 'item_count', 'seller_count', 'product_count',
                  'category_count', 'estimated_delivery_days', 'same_state', 'same_city']
CATEGORICAL = ['customer_state', 'main_seller_state', 'main_product_category']
GROUPS = {'seller': 'main_seller_id', 'category': 'main_product_category', 'route': 'route',
          'customer_state': 'customer_state'}
GROUP_ROLLING = [f'{g}_{m}_{w}d' for g in GROUPS for m in ('late_rate', 'avg_delivery_days') for w in WINDOWS]
GROUP_ROLLING += [f'{g}_slow_rate_14d' for g in GROUPS]
PLATFORM_FEATURES = [f'global_{m}_{w}d' for m in ('late_rate', 'avg_delivery_days') for w in WINDOWS] + [
    'global_slow_rate_14d', 'global_overdue_share', 'platform_load_ratio']
RELATIVE_FEATURES = [f'{g}_late_lift_90d' for g in GROUPS] + [
    'route_slack_days', 'seller_slack_days', 'route_slack_ratio', 'estimated_days_vs_platform']
WORKLOAD_FEATURES = ['seller_orders_7d', 'seller_orders_30d', 'seller_orders_90d', 'seller_open_orders',
                     'seller_overdue_orders', 'seller_load_ratio']
CANDIDATES = ORDER_FEATURES + GROUP_ROLLING + PLATFORM_FEATURES + RELATIVE_FEATURES + WORKLOAD_FEATURES
_EPOCH = pd.Timestamp('2010-01-01')
_SPAN = 2 ** 32


def _seconds(t):
    return ((pd.Series(t).reset_index(drop=True) - _EPOCH) // pd.Timedelta(seconds=1)).to_numpy()


class EventWindow:
    """Đếm/cộng sự kiện theo nhóm trong [t - days, t); sự kiện đúng thời điểm t bị loại."""

    def __init__(self, codes, times, values=None):
        ok = pd.Series(times).notna().to_numpy()
        codes = np.asarray(codes)[ok]
        key = codes.astype('int64') * _SPAN + _seconds(pd.Series(times)[ok]).astype('int64')
        order = np.argsort(key, kind='stable')
        self.key = key[order]
        values = np.ones(ok.sum()) if values is None else np.asarray(values, float)[ok]
        self.cum = np.r_[0, np.cumsum(values[order])]

    def query(self, codes, times, days=None):
        codes, sec = np.asarray(codes).astype('int64'), _seconds(times).astype('int64')
        hi = np.searchsorted(self.key, codes * _SPAN + sec, side='left')
        start = np.zeros_like(sec) if days is None else np.maximum(sec - days * 86400, 0)
        lo = np.searchsorted(self.key, codes * _SPAN + start, side='left')
        return hi - lo, self.cum[hi] - self.cum[lo]


def add_features(o):
    """Tạo toàn bộ đặc trưng ứng viên. Không trả về cột đếm tích lũy từ đầu kỳ.

    Kết quả "trễ" được biết tại 00:00 ngày sau hạn giao (chưa giao = quá hạn), kết quả
    "đúng hạn" được biết tại lúc giao. Trạng thái cuối của đơn không được sử dụng.
    """
    o = o.copy()
    t = o.purchase_timestamp
    due_passed = o.estimated_delivery.dt.normalize() + DAY
    on_time = o.actual_delivery.notna() & (o.actual_delivery < due_passed)
    resolved_at = o.actual_delivery.where(on_time, due_passed)
    missed = (~on_time).astype(float)
    delivery_days = (o.actual_delivery.dt.normalize() - t.dt.normalize()).dt.days

    o['purchase_day_of_week'], o['purchase_hour'], o['purchase_day'] = t.dt.dayofweek, t.dt.hour, t.dt.day
    o['freight_ratio'] = o.total_freight / o.total_price.replace(0, np.nan)
    o['freight_per_item'] = o.total_freight / o.item_count
    o['estimated_delivery_days'] = (o.estimated_delivery.dt.normalize() - t.dt.normalize()).dt.days
    o['same_state'] = (o.customer_state == o.main_seller_state).astype(int)
    o['same_city'] = (o.same_state.eq(1) & (o.customer_city == o.main_seller_city)).astype(int)
    o['route'] = o.main_seller_state.fillna('Unknown') + '_' + o.customer_state.fillna('Unknown')

    zero = np.zeros(len(o), int)
    prior = {}
    for metric, times, values in [('late_rate', resolved_at, missed),
                                  ('avg_delivery_days', o.actual_delivery, delivery_days)]:
        platform = EventWindow(zero, times, values)
        for w in WINDOWS:
            n, total = platform.query(zero, t, w)
            rate = np.divide(total, n, out=np.full(len(o), np.nan), where=n > 0)
            prior[metric, w] = rate
            o[f'global_{metric}_{w}d'] = rate
        for g, col in GROUPS.items():
            codes = pd.factorize(o[col].fillna('Unknown'))[0]
            events = EventWindow(codes, times, values)
            for w in WINDOWS:
                n, total = events.query(codes, t, w)
                # Smoothing: nhóm ít đơn bị kéo về mức toàn sàn của cùng cửa sổ.
                o[f'{g}_{metric}_{w}d'] = (total + SMOOTHING * prior[metric, w]) / (n + SMOOTHING)

    for g in GROUPS:
        o[f'{g}_late_lift_90d'] = o[f'{g}_late_rate_90d'] - o.global_late_rate_90d
    o['route_slack_days'] = o.estimated_delivery_days - o.route_avg_delivery_days_60d
    o['seller_slack_days'] = o.estimated_delivery_days - o.seller_avg_delivery_days_60d
    o['route_slack_ratio'] = o.estimated_delivery_days / o.route_avg_delivery_days_60d

    seller = pd.factorize(o.main_seller_id)[0]
    placed = EventWindow(seller, t)
    for w in (7, 30, 90):
        o[f'seller_orders_{w}d'] = placed.query(seller, t, w)[0]
    o['seller_load_ratio'] = (o.seller_orders_7d + 1) / (o.seller_orders_90d * 7 / 90 + 1)
    all_placed = EventWindow(zero, t, o.estimated_delivery_days)
    n7, n90 = all_placed.query(zero, t, 7)[0], all_placed.query(zero, t, 90)[0]
    o['platform_load_ratio'] = (n7 + 1) / (n90 * 7 / 90 + 1)
    n30, promised = all_placed.query(zero, t, 30)
    o['estimated_days_vs_platform'] = o.estimated_delivery_days - np.divide(
        promised, n30, out=np.full(len(o), np.nan), where=n30 > 0)

    # Chỉ báo sớm: tỷ lệ đơn đã qua 10 ngày mà chưa giao, biết được đúng vào ngày thứ 10.
    slow_known_at = t + SLOW_DAYS * DAY
    is_slow = (~(o.actual_delivery < slow_known_at)).astype(float)
    n, total = EventWindow(zero, slow_known_at, is_slow).query(zero, t, 14)
    slow_prior = np.divide(total, n, out=np.full(len(o), np.nan), where=n > 0)
    o['global_slow_rate_14d'] = slow_prior
    for g, col in GROUPS.items():
        codes = pd.factorize(o[col].fillna('Unknown'))[0]
        n, total = EventWindow(codes, slow_known_at, is_slow).query(codes, t, 14)
        o[f'{g}_slow_rate_14d'] = (total + SMOOTHING * slow_prior) / (n + SMOOTHING)

    # Đơn đang mở: từ lúc mua đến lúc giao; ngừng theo dõi sau hạn 60 ngày (đơn hủy không tích lũy mãi).
    far = pd.Timestamp('2100-01-01')
    closed = pd.concat([o.actual_delivery.fillna(far), due_passed + 60 * DAY], axis=1).min(axis=1)
    is_missed = ~on_time.to_numpy()
    for name, codes in [('seller', seller), ('global', zero)]:
        opened = EventWindow(codes, t).query(codes, t)[0] - EventWindow(codes, closed).query(codes, t)[0]
        overdue = (EventWindow(codes[is_missed], due_passed[is_missed]).query(codes, t)[0]
                   - EventWindow(codes[is_missed], closed[is_missed]).query(codes, t)[0])
        if name == 'seller':
            o['seller_open_orders'], o['seller_overdue_orders'] = opened, overdue
        else:
            o['global_overdue_share'] = overdue / np.maximum(opened, 1)
    return o


def read_dataset():
    return pd.read_csv(DATA / 'orders_features.csv.gz', parse_dates=DATE_COLUMNS)


# ---------------------------------------------------------------- 3. Tập feature và chọn feature
FEATURE_SETS = {
    'order_only': ORDER_FEATURES,
    'order_categorical': ORDER_FEATURES + CATEGORICAL,
    'order_rolling': ORDER_FEATURES + GROUP_ROLLING,
    'order_relative': ORDER_FEATURES + RELATIVE_FEATURES,
    'relative_workload': ORDER_FEATURES + RELATIVE_FEATURES + WORKLOAD_FEATURES,
    'no_platform': ORDER_FEATURES + GROUP_ROLLING + RELATIVE_FEATURES + WORKLOAD_FEATURES,
    'all_candidates': CANDIDATES,
    'compact': ['estimated_delivery_days', 'route_slack_days', 'seller_slack_days', 'estimated_days_vs_platform',
                'route_late_lift_90d', 'seller_late_lift_90d', 'customer_state_late_lift_90d',
                'total_freight', 'same_state', 'same_city'],
}
SELECTORS = ('mi', 'mi_stable', 'permutation')


def univariate_auc(x, y):
    """AUC một biến; 0,5 = không phân biệt được, dưới 0,5 = quan hệ ngược chiều."""
    ok = x.notna()
    return roc_auc_score(y[ok], x[ok]) if y[ok].nunique() == 2 else np.nan


def mutual_information(train, features, task, sample=15000):
    s = train.sample(min(sample, len(train)), random_state=SEED)
    discrete = np.array([s[f].nunique() <= 31 for f in features])
    X = s[features].fillna(s[features].median())
    mi = mutual_info_classif(X, s[TARGET[task]], discrete_features=discrete, random_state=SEED)
    return pd.Series(mi, index=features).sort_values(ascending=False)


def drop_correlated(train, ranked, limit=0.90):
    """Giữ feature xếp hạng cao hơn khi |Spearman| > limit."""
    ranks = train[ranked].fillna(train[ranked].median()).rank()      # Spearman = Pearson trên hạng
    with np.errstate(invalid='ignore', divide='ignore'):
        corr = np.corrcoef(ranks.to_numpy(), rowvar=False)
    corr = pd.DataFrame(np.abs(corr), index=ranked, columns=ranked).fillna(0)
    kept = []
    for f in ranked:
        if all(corr.loc[f, k] <= limit for k in kept):
            kept.append(f)
    return kept


def direction_is_stable(train, feature, blocks=3):
    """Chiều quan hệ với giao trễ phải giống nhau ở các khối thời gian của tập train."""
    x, y = train[feature], train.late
    aucs = np.array([univariate_auc(x.iloc[i], y.iloc[i]) for i in np.array_split(np.arange(len(train)), blocks)])
    return bool((aucs > 0.5).all() or (aucs < 0.5).all())


def select_features(train, task, method, candidates=CANDIDATES, top=15):
    """Chọn feature CHỈ từ tập train của fold (train đã sắp theo thời gian mua)."""
    ranked = list(mutual_information(train, candidates, task).index)
    if method == 'mi_stable':
        ranked = [f for f in ranked if direction_is_stable(train, f)]
    ranked = drop_correlated(train, ranked)
    if method == 'permutation':
        cut = int(len(train) * 0.8)          # 20% cuối theo thời gian làm tập kiểm tra nội bộ
        inner, recent = train.iloc[:cut], train.iloc[cut:]
        model = fit_tree(inner, task, {**REFERENCE_TREE, 'features': ranked})
        scoring = 'average_precision' if task == 'binary' else 'f1_macro'
        imp = permutation_importance(model, recent[ranked], recent[TARGET[task]], scoring=scoring,
                                     n_repeats=3, random_state=SEED)
        ranked = list(pd.Series(imp.importances_mean, index=ranked).sort_values(ascending=False).index)
    return ranked[:top]


# ---------------------------------------------------------------- 4. Kiểm chứng theo thời gian
REFERENCE_TREE = {'max_depth': 6, 'min_samples_leaf': 100, 'class_weight': 'balanced'}


def label_known_at(d, task):
    """Thời điểm nhãn chắc chắn biết: hết ngày đến hạn (binary), hết hạn + 7 ngày (multi).

    Một đơn quá hạn mà chưa giao đã là đơn trễ, nên không cần chờ ngày giao thực tế.
    """
    return d.estimated_delivery.dt.normalize() + (1 if task == 'binary' else 8) * DAY


def training_window(d, cutoff, task, scheme='expanding', days=ROLLING_DAYS):
    mask = label_known_at(d, task) <= cutoff
    if scheme == 'rolling':
        mask &= d.purchase_timestamp >= cutoff - days * DAY
    train = d[mask & (d.purchase_timestamp < cutoff)]
    assert (label_known_at(train, task) <= cutoff).all()
    return train


def validation_month(d, start):
    """Đơn mua trong tháng; nhãn phải biết trước TEST_START thì mới được dùng để chọn mô hình."""
    end = start + pd.offsets.MonthBegin(1)
    return d[(d.purchase_timestamp >= start) & (d.purchase_timestamp < end)
             & (label_known_at(d, 'multi') <= TEST_START)]


def recent_unlabelled(d, cutoff, days=30):
    """Đơn mua trong 30 ngày trước mốc huấn luyện: chỉ dùng đặc trưng, không đọc nhãn."""
    return d[(d.purchase_timestamp >= cutoff - days * DAY) & (d.purchase_timestamp < cutoff)]


def retrospective_test(d):
    test = d[d.purchase_timestamp >= TEST_START]
    assert len(test) == 18603              # đúng tập đánh giá của V01/V02
    return test


# ---------------------------------------------------------------- 5. Mô hình
def class_weights(y, mode):
    if mode != 'sqrt':
        return mode                          # None hoặc 'balanced'
    counts = y.value_counts()
    return {k: float(np.sqrt(len(y) / (len(counts) * n))) for k, n in counts.items()}


def resample(train, features, task, mode, ratio=4):
    """Cân bằng một phần tập train (đa số : thiểu số = 4 : 1, cùng quy tắc với V01/V02)."""
    target = TARGET[task]
    counts = train[target].value_counts()
    rng = np.random.default_rng(SEED)
    if mode == 'smotenc':
        from imblearn.over_sampling import SMOTE, SMOTENC
        X = train[features].copy()
        numeric = [f for f in features if f not in CATEGORICAL]
        X[numeric] = X[numeric].fillna(X[numeric].median()).astype(float)
        nominal = [f for f in features if f in CATEGORICAL + ['same_state', 'same_city']]
        goal = {k: max(n, counts[0] // ratio) for k, n in counts.items() if k != 0}
        # Không có cột phân loại thì SMOTENC không áp dụng được; SMOTE là trường hợp tương đương.
        sampler = (SMOTENC(categorical_features=nominal, sampling_strategy=goal, random_state=SEED) if nominal
                   else SMOTE(sampling_strategy=goal, random_state=SEED))
        return sampler.fit_resample(X, train[target])
    parts = []
    for k, n in counts.sort_index().items():
        size = n
        if mode == 'under' and k == 0:
            size = min(n, ratio * counts.drop(0).max())
        if mode == 'over' and k != 0:
            size = max(n, counts[0] // ratio)
        rows = train[train[target] == k]
        parts.append(rows.iloc[rng.choice(n, size, replace=size > n)])
    sample = pd.concat(parts).sort_index(kind='stable')
    return sample[features], sample[target]


def fit_tree(train, task, config):
    """config: features + tùy chọn dummy / sampling + tham số DecisionTreeClassifier."""
    cfg = {k: v for k, v in config.items() if k not in ('name', 'features', 'selector', 'scheme')}
    features, sampling, dummy = config['features'], cfg.pop('sampling', None), cfg.pop('dummy', False)
    X, y = resample(train, features, task, sampling) if sampling else (train[features], train[TARGET[task]])
    categorical = [f for f in features if f in CATEGORICAL]
    numeric = [f for f in features if f not in CATEGORICAL]
    prep = ColumnTransformer(
        [('num', SimpleImputer(strategy='median', keep_empty_features=True), numeric),
         ('cat', OneHotEncoder(handle_unknown='ignore', min_frequency=50, sparse_output=False), categorical)],
        verbose_feature_names_out=False)
    if dummy:
        model = DummyClassifier(strategy='most_frequent')
    else:
        cfg['class_weight'] = class_weights(y, cfg.get('class_weight'))
        model = DecisionTreeClassifier(random_state=SEED, **cfg)
    return Pipeline([('prep', prep), ('tree', model)]).fit(X, y)


_SELECTED = {}


def resolve_features(train, task, config):
    """Biến tên tập feature / bộ chọn thành danh sách cột, chỉ nhìn tập train."""
    if config.get('selector'):
        # Khóa nhớ tạm xác định duy nhất tập train, nên không lẫn giữa các fold.
        key = (task, config['selector'], len(train), train.order_id.iloc[0], train.order_id.iloc[-1])
        if key not in _SELECTED:
            _SELECTED[key] = select_features(train, task, config['selector'])
        return _SELECTED[key]
    f = config['features']
    return FEATURE_SETS[f] if isinstance(f, str) else list(f)


# ---------------------------------------------------------------- 6. Metric và ngưỡng
QUOTAS = np.round(np.arange(0.02, 0.41, 0.02), 2)
CUTOFFS = np.round(np.arange(0.05, 0.96, 0.025), 3)


def scores(y, pred, task, prob=None):
    y, pred = np.asarray(y), np.asarray(pred)
    labels = LABELS[task]
    f1 = dict(labels=labels, zero_division=0)
    out = {'accuracy': accuracy_score(y, pred),
           'balanced_accuracy': recall_score(y, pred, average='macro', **f1),
           'macro_precision': precision_score(y, pred, average='macro', **f1),
           'macro_f1': f1_score(y, pred, average='macro', **f1),
           'weighted_f1': f1_score(y, pred, average='weighted', **f1)}
    late, flagged = y > 0, pred > 0
    out.update(late_precision=precision_score(late, flagged, zero_division=0),
               late_recall=recall_score(late, flagged, zero_division=0),
               true_alerts=int((late & flagged).sum()), false_alerts=int((~late & flagged).sum()),
               missed_late=int((late & ~flagged).sum()))
    if task == 'multi':
        out['severe_recall'] = recall_score(y == 3, pred == 3, zero_division=0)
        out['severe_precision'] = precision_score(y == 3, pred == 3, zero_division=0)
    if prob is not None:
        out['average_precision'] = average_precision_score(late, prob)
        out['roc_auc'] = roc_auc_score(late, prob)
    return out


def late_probability(model, X):
    """P(trễ) = 1 - P(đúng hạn), dùng được cho cả hai bài toán."""
    p = model.predict_proba(X)
    return 1 - p[:, list(model.classes_).index(0)]


def quota_cutoff(reference_scores, quota):
    """Ngưỡng sao cho khoảng `quota` đơn gần đây (chưa cần nhãn) bị cảnh báo."""
    return float(np.quantile(reference_scores, 1 - quota, method='higher'))


def run_folds(d, task, config, starts=FOLD_STARTS):
    """Huấn luyện lại ở từng fold; trả về dự báo ngoài mẫu và điểm của đơn tham chiếu."""
    out = []
    for start in starts:
        train = training_window(d, start, task, config.get('scheme', 'expanding'))
        valid = validation_month(d, start)
        features = resolve_features(train, task, config)
        model = fit_tree(train, task, {**config, 'features': features})
        out.append({'fold': start.strftime('%Y-%m'), 'y': valid[TARGET[task]].to_numpy(),
                    'pred': model.predict(valid[features]), 'prob': late_probability(model, valid[features]),
                    'reference': late_probability(model, recent_unlabelled(d, start)[features]),
                    'features': features, 'train_orders': len(train),
                    'train_macro_f1': f1_score(train[TARGET[task]], model.predict(train[features]),
                                               average='macro')})
    return out


def _macro_f1(y, flag):
    """Macro F1 nhị phân tính nhanh từ ma trận nhầm lẫn."""
    tp, fp, fn = (y & flag).sum(), (~y & flag).sum(), (y & ~flag).sum()
    tn = len(y) - tp - fp - fn
    return (2 * tp / max(2 * tp + fp + fn, 1) + 2 * tn / max(2 * tn + fp + fn, 1)) / 2


def flag_late(fold, rule, value):
    cutoff = value if rule == 'fixed' else quota_cutoff(fold['reference'], value)
    return fold['prob'] >= cutoff


def choose_threshold(folds, rule):
    """Giá trị ngưỡng có trung bình Macro F1 theo fold cao nhất."""
    grid = CUTOFFS if rule == 'fixed' else QUOTAS
    mean = [np.mean([_macro_f1(f['y'] > 0, flag_late(f, rule, v)) for f in folds]) for v in grid]
    return float(grid[int(np.argmax(mean))]), pd.Series(mean, index=grid)


WARMUP = 2      # 2 fold đầu chỉ dùng để chọn ngưỡng ban đầu


def evaluate_folds(folds, task, rule='argmax'):
    """Bảng metric theo fold. Ngưỡng của fold k chỉ chọn từ các fold trước k (không lạc quan)."""
    rows = []
    for k in range(WARMUP, len(folds)):
        f = folds[k]
        if task == 'binary' and rule != 'argmax':
            value = choose_threshold(folds[:k], rule)[0]
            pred = flag_late(f, rule, value).astype(int)
        else:
            value, pred = np.nan, f['pred']
        rows.append({'fold': f['fold'], 'threshold_value': value, 'train_macro_f1': f['train_macro_f1'],
                     'n_features': len(f['features']), **scores(f['y'], pred, task, f['prob'])})
    return pd.DataFrame(rows)


def compare_configs(d, task, configs, rules=('argmax',), n_jobs=6):
    """Chạy nhiều cấu hình; trả về bảng trung bình theo fold, bảng chi tiết và dự báo từng fold."""
    runs = Parallel(n_jobs=n_jobs, prefer='threads')(delayed(run_folds)(d, task, c) for c in configs)
    detail = pd.concat([evaluate_folds(r, task, rule).assign(model=c['name'], scheme=c.get('scheme', 'expanding'), rule=rule)
                        for c, r in zip(configs, runs) for rule in rules], ignore_index=True)
    keys = ['model', 'scheme', 'rule']
    grouped = detail.groupby(keys, sort=False)
    mean = grouped.mean(numeric_only=True)
    mean.insert(0, 'macro_f1_std', grouped.macro_f1.std())
    mean.insert(1, 'macro_f1_worst', grouped.macro_f1.min())
    return mean.reset_index(), detail, {(c['name'], c.get('scheme', 'expanding')): r for c, r in zip(configs, runs)}


def robust_rank(table):
    """Tiêu chí chọn mô hình, cố định trước: trung bình Macro F1 trừ nửa độ lệch chuẩn giữa các fold.

    Phạt cấu hình chỉ tốt ở một vài tháng — nguyên nhân thất bại chính của V02.
    """
    table = table.copy()
    table['selection_score'] = table.macro_f1 - 0.5 * table.macro_f1_std
    return table.sort_values(['selection_score', 'average_precision', 'model', 'scheme', 'rule'],
                             ascending=[False, False, True, True, True]).reset_index(drop=True)


def load_previous(version):
    """Nạp dt_utils.py của V01/V02 ở chế độ chỉ đọc (không ghi __pycache__, không sửa file)."""
    import importlib.util
    import sys
    old, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec = importlib.util.spec_from_file_location(f'dt_utils_{version}', DIR.parent / version / 'dt_utils.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = old
    return module


# ---------------------------------------------------------------- 7. Biểu đồ
INK, MUTED, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
PALETTE = ['#257de0', '#f47230', '#00b894', '#f2a600']
VERSION_COLORS = {'V01': PALETTE[0], 'V02': PALETTE[1], 'V03': PALETTE[2], 'Dummy': AXIS}
SEQUENTIAL = LinearSegmentedColormap.from_list('blue', ['#ffffff', '#cce3fd', '#6aabf1', '#257de0', '#0e3d7e'])
DIVERGING = LinearSegmentedColormap.from_list('blue_red', ['#1757ac', '#84b9f3', '#efefef', '#f2a3a3', '#dc3c3d'])
plt.rcParams.update({
    'figure.dpi': 110, 'savefig.dpi': 130, 'figure.facecolor': 'white', 'font.size': 9.5,
    'text.color': INK, 'axes.labelcolor': MUTED, 'xtick.color': MUTED, 'ytick.color': MUTED,
    'axes.edgecolor': AXIS, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
    'grid.color': GRID, 'grid.linewidth': 0.8, 'axes.axisbelow': True, 'axes.titlesize': 11,
    'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'lines.linewidth': 2, 'lines.markersize': 6,
    'legend.frameon': False, 'axes.prop_cycle': plt.cycler(color=PALETTE)})


def save_figure(fig, name):
    fig.savefig(RESULTS / f'{name}.png', bbox_inches='tight', metadata={'Software': None})
    plt.show()


def plot_confusion(ax, matrix, names, title):
    """Màu theo tỷ lệ trong từng lớp thực tế, chữ là số đơn (và % theo hàng)."""
    matrix = np.asarray(matrix)
    share = matrix / matrix.sum(axis=1, keepdims=True)
    ax.imshow(share, cmap=SEQUENTIAL, vmin=0, vmax=1)
    for i in range(len(names)):
        for j in range(len(names)):
            ax.text(j, i, f'{matrix[i, j]:,}\n{share[i, j]:.1%}', ha='center', va='center',
                    color='white' if share[i, j] > 0.5 else INK, fontsize=9)
    ax.set_xticks(range(len(names)), names, rotation=20, ha='right')
    ax.set_yticks(range(len(names)), names)
    ax.grid(False)
    ax.set(xlabel='Dự đoán', ylabel='Thực tế', title=title)


def save_table(df, name, index=False):
    df.to_csv(RESULTS / f'{name}.csv', index=index, encoding='utf-8-sig', float_format='%.6f')
    return df


# ---------------------------------------------------------------- 8. Diễn giải
_GROUP_VI = {'seller': 'seller', 'category': 'nhóm hàng', 'route': 'tuyến (bang bán → bang mua)',
             'customer_state': 'bang khách hàng', 'global': 'toàn sàn'}
DESCRIPTIONS = {
    'purchase_day_of_week': 'thứ trong tuần (0 = thứ Hai)', 'purchase_hour': 'giờ mua', 'purchase_day': 'ngày trong tháng',
    'total_price': 'tổng giá trị hàng (BRL)', 'total_freight': 'tổng phí vận chuyển (BRL)',
    'freight_ratio': 'phí vận chuyển / giá trị hàng', 'freight_per_item': 'phí vận chuyển mỗi mặt hàng (BRL)',
    'item_count': 'số mặt hàng', 'seller_count': 'số seller', 'product_count': 'số sản phẩm khác nhau',
    'category_count': 'số nhóm hàng', 'estimated_delivery_days': 'số ngày giao cam kết',
    'same_state': 'khách và seller cùng bang', 'same_city': 'khách và seller cùng thành phố',
    'global_overdue_share': 'tỷ lệ đơn quá hạn trong các đơn đang mở toàn sàn',
    'platform_load_ratio': 'nhịp đơn 7 ngày so với 90 ngày của toàn sàn',
    'route_slack_days': 'số ngày dư so với thời gian giao trung bình 60 ngày của tuyến',
    'seller_slack_days': 'số ngày dư so với thời gian giao trung bình 60 ngày của seller',
    'route_slack_ratio': 'số ngày cam kết / thời gian giao trung bình của tuyến',
    'estimated_days_vs_platform': 'số ngày cam kết so với mức cam kết trung bình 30 ngày toàn sàn',
    'seller_orders_7d': 'số đơn của seller trong 7 ngày', 'seller_orders_30d': 'số đơn của seller trong 30 ngày',
    'seller_orders_90d': 'số đơn của seller trong 90 ngày', 'seller_open_orders': 'số đơn seller đang xử lý',
    'seller_overdue_orders': 'số đơn seller đang quá hạn',
    'seller_load_ratio': 'nhịp đơn 7 ngày so với 90 ngày của seller',
    'customer_state': 'bang khách hàng', 'main_seller_state': 'bang seller', 'main_product_category': 'nhóm hàng'}
for _g, _name in _GROUP_VI.items():
    for _w in WINDOWS:
        DESCRIPTIONS[f'{_g}_late_rate_{_w}d'] = f'tỷ lệ trễ {_w} ngày của {_name}'
        DESCRIPTIONS[f'{_g}_avg_delivery_days_{_w}d'] = f'số ngày giao trung bình {_w} ngày của {_name}'
    DESCRIPTIONS[f'{_g}_slow_rate_14d'] = f'tỷ lệ đơn quá {SLOW_DAYS} ngày chưa giao (14 ngày gần nhất) của {_name}'
    DESCRIPTIONS[f'{_g}_late_lift_90d'] = f'chênh lệch tỷ lệ trễ 90 ngày của {_name} so với toàn sàn'


def extract_rules(pipeline, features, data):
    """Mỗi lá thành một luật; số đơn và tỷ lệ trễ tính trên `data` với phân bố thật (không trọng số)."""
    tree = pipeline['tree'].tree_
    names = list(pipeline['prep'].get_feature_names_out())
    leaf_of = pipeline['tree'].apply(pipeline['prep'].transform(data[features]))
    prob = late_probability(pipeline, data[features])
    overall, rules = data.late.mean(), []

    def walk(node, bounds):
        if tree.children_left[node] == -1:
            mask = leaf_of == node
            if not mask.any():
                return
            parts = []
            for f, (lo, hi) in bounds.items():
                label = DESCRIPTIONS.get(f, f)
                if np.isfinite(lo) and np.isfinite(hi):
                    parts.append(f'{lo:.3g} < {label} ≤ {hi:.3g}')
                else:
                    parts.append(f'{label} > {lo:.3g}' if np.isfinite(lo) else f'{label} ≤ {hi:.3g}')
            rows = data[mask]
            rules.append({'leaf': int(node), 'rule': ' VÀ '.join(parts), 'orders': len(rows),
                          'late_rate': rows.late.mean(), 'severe_rate': (rows.delay_severity == 3).mean(),
                          'lift': rows.late.mean() / overall, 'model_score': prob[mask][0],
                          'predicted_class': int(pipeline['tree'].classes_[tree.value[node][0].argmax()])})
            return
        name, cut = names[tree.feature[node]], tree.threshold[node]
        lo, hi = bounds.get(name, (-np.inf, np.inf))
        walk(tree.children_left[node], {**bounds, name: (lo, min(hi, cut))})
        walk(tree.children_right[node], {**bounds, name: (max(lo, cut), hi)})

    walk(0, {})
    return pd.DataFrame(rules).sort_values(['model_score', 'leaf'], ascending=[False, True]).reset_index(drop=True)


def bootstrap_macro_f1(y, predictions, task, repeats=1000):
    """Bootstrap theo đơn; mọi mô hình dùng chung mẫu để so sánh theo cặp."""
    k, rng, y = len(LABELS[task]), np.random.default_rng(SEED), np.asarray(y)
    cells = {m: y * k + np.asarray(p) for m, p in predictions.items()}
    draws = {m: np.empty(repeats) for m in cells}
    for r in range(repeats):
        idx = rng.integers(0, len(y), len(y))
        for m, c in cells.items():
            cm = np.bincount(c[idx], minlength=k * k).reshape(k, k)
            draws[m][r] = np.mean(2 * np.diag(cm) / np.maximum(cm.sum(0) + cm.sum(1), 1))
    return pd.DataFrame(draws)

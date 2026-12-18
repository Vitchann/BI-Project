"""Independent audit of the workbook and benchmarks for the ten PivotTables."""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent / 'data/processed/olist.xlsx'
OUT = HERE / 'checks'
KEY = ['order_id', 'order_item_id']
CAT = 'product_category_name_english'
STATE = 'customer_state'
MONTH = 'year_month'
DIMS = {'DimCustomer': ('customer_id', 98666), 'DimProduct': ('product_id', 32951),
        'DimSeller': ('seller_id', 3095), 'DimDate': ('order_date', 616),
        'DimOrderStatus': ('order_status', 7)}
tests = []


def check(name, value, target=0):
    tests.append((name, value, target, 'PASS' if value == target else 'FAIL'))


def compare(a, b, cols, title):
    for col in cols:
        x, y = a[col], b[col]
        check(title + ' / ' + col, int((~(x.eq(y).fillna(False) | (x.isna() & y.isna()))).sum()))


def day(series):
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_datetime(series, unit='D', origin='1899-12-30').dt.normalize()
    return pd.to_datetime(series).dt.normalize()


def load():
    with pd.ExcelFile(BOOK, engine='openpyxl') as book:
        tabs = {}
        for name in ['FactSales', 'PreparedData', 'SourceData', *DIMS]:
            print('Reading', name, flush=True)
            df = book.parse(name, keep_default_na=False, na_values=[''])
            for c in ['order_date', 'order_purchase_timestamp', 'order_delivered_customer_date',
                      'order_estimated_delivery_date']:
                if c in df:
                    df[c] = day(df[c])
            check(name + ' rows', len(df), DIMS[name][1] if name in DIMS else 112650)
            keys = [DIMS[name][0]] if name in DIMS else KEY
            check(name + ' empty keys', int(df[keys].isna().any(axis=1).sum()))
            check(name + ' duplicate keys', int(df.duplicated(keys).sum()))
            tabs[name] = df.sort_values(keys).reset_index(drop=True)
    f, p, raw = (tabs[n] for n in ['FactSales', 'PreparedData', 'SourceData'])
    for c in ['product_category_name', CAT]:
        raw[c] = raw[c].fillna('Unknown')
    compare(p, raw, raw.columns, 'Prepared vs Source (calendar days)')
    compare(f, p, f.columns, 'Fact vs Prepared')
    for name, (k, _) in DIMS.items():
        dim = tabs[name]
        check(name + ' orphan fact rows', int((~f[k].isin(dim[k])).sum()))
        if dim[k].is_unique:
            compare(p, dim.set_index(k).reindex(f[k]).reset_index(drop=True),
                    [c for c in dim if c in p and c != k], name + ' vs Prepared')
    d = tabs['DimDate']
    check('DimDate year', int(d.year.ne(d.order_date.dt.year).sum()))
    check('DimDate month', int(d.month.ne(d.order_date.dt.month).sum()))
    check('DimDate year_month', int(d.year_month.ne(d.order_date.dt.strftime('%Y-%m')).sum()))
    check('Order date mismatch', int(f.order_date.ne(f.order_purchase_timestamp).sum()))
    check('Missing price / freight', int(f[['price', 'freight_value']].isna().sum().sum()))
    check('Orders', f.order_id.nunique(), 98666)
    check('Total price BRL', round(f.price.sum(), 2), 13591643.70)
    check('Total freight BRL', round(f.freight_value.sum(), 2), 2251909.54)
    delta = (f.order_delivered_customer_date - f.order_estimated_delivery_date).dt.days
    gap = delta.where(f.order_status.eq('delivered'))
    outcome = gap.gt(0).map({True: 'Late', False: 'On time'}).where(gap.notna(), 'Not eligible')
    compare(f, pd.DataFrame(dict(delay_days=gap, delivery_outcome=outcome)),
            ['delay_days', 'delivery_outcome'], 'Recomputed')
    f[MONTH] = f.order_date.dt.strftime('%Y-%m')
    f[STATE], f[CAT] = p[STATE], p[CAT]
    f['eligible'], f['late'] = gap.notna(), gap.gt(0)
    check('Orders with inconsistent item attributes', int(f.groupby('order_id')[
        [STATE, MONTH, 'order_status', 'customer_id', 'eligible', 'late']].nunique().gt(1).any(axis=1).sum()))
    s = f.loc[f.order_status.eq('delivered')].copy()
    check('Delivered rows', len(s), 110197)
    check('Delivered orders', s.order_id.nunique(), 96478)
    check('Delivered price BRL', round(s.price.sum(), 2), 13221498.11)
    check('Delivered freight BRL', round(s.freight_value.sum(), 2), 2198275.64)
    check('Eligible orders', s.loc[s.eligible, 'order_id'].nunique(), 96470)
    check('Late orders', s.loc[s.late, 'order_id'].nunique(), 6534)
    return s


def benchmarks(s):
    def totals(group):
        return s.groupby(group, dropna=False).agg(
            sales_brl=('price', 'sum'), orders=('order_id', 'nunique'),
            items=('order_id', 'size'), freight_brl=('freight_value', 'sum')).round(2)

    def rank(df, by):
        return df.sort_values(by, ascending=False, kind='stable')

    def rates(group):
        t = s[s.eligible].drop_duplicates('order_id').groupby(group).agg(
            late_orders=('late', 'sum'), eligible_orders=('order_id', 'size'))
        t['late_rate_pct'] = (100*t.late_orders/t.eligible_orders).round(6)
        return t

    cat, states = totals(CAT), totals(STATE)
    states['aov_brl'] = (states.sales_brl/states.orders).round(4)
    return [
        pd.DataFrame([dict(sales_brl=round(s.price.sum(), 2), orders=s.order_id.nunique(),
                           items=len(s))], index=pd.Index(['delivered'], name='order_status')),
        totals(MONTH)[['sales_brl', 'orders']],
        rank(cat[['sales_brl']], 'sales_brl').head(10),
        rank(states[['sales_brl']], 'sales_brl'),
        rank(totals('seller_id')[['sales_brl']], 'sales_brl').head(10),
        rank(cat[['items']], 'items'),
        rank(states[['sales_brl', 'orders', 'aov_brl']], 'aov_brl'),
        rank(states[['freight_brl']], 'freight_brl'),
        rates(MONTH), rank(rates(STATE), 'late_rate_pct')]


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    sales = load()
    results = pd.DataFrame(tests, columns=['check', 'actual', 'expected', 'status'])
    results.to_csv(OUT/'validation.csv', index=False, encoding='utf-8-sig')
    print(results.status.value_counts())
    if results.status.ne('PASS').any():
        raise ValueError(results[results.status.eq('FAIL')].to_string(index=False))
    for i, table in enumerate(benchmarks(sales), 1):
        table.to_csv(OUT/f'BQ{i:02d}.csv', encoding='utf-8-sig')
        print(i, table.head(2))


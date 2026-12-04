import polars as pl
from cleaning import clean, load_raw

def summarize(df, groups):
    return df.group_by(groups).agg(pl.len().alias('customers'),pl.col('churn').mean().alias('churn_rate')).sort(groups)

if __name__ == '__main__':
    df = clean(load_raw())
    print('Churn by contract type:\n', summarize(df,['contract_type']))
    print('Churn by internet service and tech support:\n',summarize(df,['internet_service','tech_support']))
    q = (pl.scan_csv('data/raw/churn_raw.csv').unique(subset=['customer_id'],keep='first',maintain_order=True)
         .filter(pl.col('age').is_between(18,100) & (pl.col('monthly_charges') > 0))
         .with_columns(pl.col('contract_type').replace({'month-to-month':'Month-to-month'})))
    q = summarize(q,['contract_type'])
    print('Lazy plan:\n', q.explain())
    print(q.collect())

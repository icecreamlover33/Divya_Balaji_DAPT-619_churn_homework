import polars as pl

def load_raw(path='data/raw/churn_raw.csv'):
    return pl.read_csv(path)

def clean(df):
    return (df.unique(subset=['customer_id'], keep='first', maintain_order=True)
        .filter(pl.col('age').is_between(18, 100) & (pl.col('monthly_charges') > 0))
        .with_columns(pl.col('contract_type').replace({'month-to-month':'Month-to-month'}),
                      pl.col('payment_method').str.strip_chars(),
                      pl.when(pl.col('total_charges').is_null() & (pl.col('tenure_months') == 0)).then(0.0).otherwise(pl.col('total_charges')).alias('total_charges'))
        .drop('cancellation_reason', strict=False))

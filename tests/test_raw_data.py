import pytest
import polars as pl
from cleaning import load_raw

@pytest.fixture(scope='module')
def raw(): return load_raw()

def test_churn_is_binary(raw):
    assert set(raw['churn'].unique()) <= {0, 1}

def test_customer_id_unique(raw):
    assert raw.height == raw['customer_id'].n_unique()

def test_age(raw):
    assert raw.filter(~pl.col('age').is_between(18,100)).is_empty()

def test_monthly_charges(raw):
    assert raw.filter(pl.col('monthly_charges') <= 0).is_empty()

def test_total_charges(raw):
    assert raw['total_charges'].null_count() == 0

@pytest.mark.parametrize('column,labels', [('contract_type', {'Month-to-month','One year','Two year'}), ('payment_method', {'Credit card','Bank transfer','Mailed check','Electronic check'})])
def test_categories(raw,column,labels):
    assert set(raw[column].unique()) <= labels

def test_tenure(raw):
    assert raw.filter(~pl.col('tenure_months').is_between(0,72)).is_empty()

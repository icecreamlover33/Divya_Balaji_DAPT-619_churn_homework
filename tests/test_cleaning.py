import polars as pl
import pytest
from cleaning import clean

@pytest.fixture
def tiny():
    return pl.DataFrame({'customer_id':['A','A','B','C','D'], 'age':[35,35,42,0,40], 'monthly_charges':[50.,50.,60.,30.,-5.], 'tenure_months':[0,0,3,4,2], 'total_charges':[None,None,180.,120.,10.], 'contract_type':['month-to-month']*5,'payment_method':['Electronic check ']*5,'cancellation_reason':[None]*5,'churn':[0,0,1,0,1]})

def test_duplicates(tiny):
    assert clean(tiny)['customer_id'].n_unique() == clean(tiny).height

def test_invalid_rows(tiny):
    assert clean(tiny)['customer_id'].to_list() == ['A','B']

def test_labels(tiny):
    assert clean(tiny)['contract_type'].to_list() == ['Month-to-month']*2
    assert clean(tiny)['payment_method'].to_list() == ['Electronic check']*2

def test_missing_charges(tiny):
    assert clean(tiny)['total_charges'].to_list() == [0.,180.]

def test_leakage(tiny):
    assert 'cancellation_reason' not in clean(tiny).columns

def test_input_unchanged(tiny):
    original = tiny.clone()
    clean(tiny)
    assert tiny.equals(original)

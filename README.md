# Customer churn: [your name]

DAPT 619 · Fall 2026 homework

## How to run

Clone your submitted repository, enter its root, create a Python 3.12 environment, then run:

```bash
python -m pip install -r requirements.txt
python -m pytest -v
python src/app.py
```

The six raw-data checks for duplicate IDs, age, monthly charges, missing total charges and the two category columns are expected to fail. All cleaning tests should pass.

## 1. Data issues

Counts refer to raw rows before cleaning.

| Problem | Rows affected | How found | Decision and rationale |
|---|---:|---|---|
| Duplicate IDs | 20 extra rows | Count minus unique IDs | Keep first record to prevent duplicate customer weighting. |
| Invalid age | 35 | Age outside 18–100 | Remove records with age zero; true age is unknown. |
| Negative monthly charges | 4 | Monthly charges <= 0 | Remove invalid billing records rather than invent values. |
| Missing total charges | 42 | Null count and tenure check | Set to zero because all affected customers have zero tenure. |
| Contract capitalization | 40 | Unexpected category | Map month-to-month to Month-to-month. |
| Payment whitespace | 31 | Compare to trimmed values | Strip whitespace to avoid false categories. |
| Cancellation reason | 877 non-null | Inspect reason by target | Drop from modeling and cleaned data because it is known after churn. |
| Customer ID | All rows | Identifier inspection | Retain for cleaning, exclude from prediction to avoid learning arbitrary identifiers. |

Final pytest output: 

tests/test_cleaning.py::test_duplicates PASSED                                                                                                   [  7%]
tests/test_cleaning.py::test_invalid_rows PASSED                                                                                                 [ 14%]
tests/test_cleaning.py::test_labels PASSED                                                                                                       [ 21%]
tests/test_cleaning.py::test_missing_charges PASSED                                                                                              [ 28%]
tests/test_cleaning.py::test_leakage PASSED                                                                                                      [ 35%]
tests/test_cleaning.py::test_input_unchanged PASSED                                                                                              [ 42%]
tests/test_raw_data.py::test_churn_is_binary PASSED                                                                                              [ 50%]
tests/test_raw_data.py::test_customer_id_unique FAILED                                                                                           [ 57%]
tests/test_raw_data.py::test_age FAILED                                                                                                          [ 64%]
tests/test_raw_data.py::test_monthly_charges FAILED                                                                                              [ 71%]
tests/test_raw_data.py::test_total_charges FAILED                                                                                                [ 78%]
tests/test_raw_data.py::test_categories[contract_type-labels0] FAILED                                                                            [ 85%]
tests/test_raw_data.py::test_categories[payment_method-labels1] FAILED                                                                           [ 92%]
tests/test_raw_data.py::test_tenure PASSED                                                                                                       [100%]

## 2. What drives churn?
Month-to-month customers have the highest churn rate at 43.81%, compared with 14.91% for one-year contracts and 7.00% for two-year contracts. Month-to-month customers are approximately 6.3 times as likely to churn as customers with two-year contracts. The retention team should prioritize investigating customers with month-to-month contracts. However, this association does not establish that longer contracts directly prevent churn.

### Churn rate by contract type

| Contract | Customers | Churn rate |
|---|---:|---:|
| Month-to-month | 1616 | 43.81% |
| One year | 731 | 14.91% |
| Two year | 614 | 7.00% |

### My question: How does churn vary with technical support across internet service types?

| Internet | Support | Customers | Churn rate |
|---|---|---:|---:|
| DSL | No | 696 | 20.26% |
| DSL | Yes | 380 | 13.42% |
| Fiber optic | No | 848 | 47.88% |
| Fiber optic | Yes | 422 | 34.36% |
| No | No internet service | 615 | 19.02% |

Fiber optic customers without technical support have the highest observed churn rate in this comparison. This association does not establish causality.

### Lazy query plan

### Lazy query plan

```
SORT BY [col("contract_type")]
  AGGREGATE[maintain_order: false]
    [len().alias("customers"), col("churn").mean().alias("churn_rate")] BY [col("contract_type")]
    FROM
     WITH_COLUMNS:
     [col("contract_type").replace([["month-to-month"], ["Month-to-month"]])]
      simple π 2/2 ["contract_type", "churn"]
        FILTER (col("age").is_between([18, 100]) & (col("monthly_charges") > 0.0))
        FROM
          simple π 4/4 ["contract_type", "churn", ... 2 other columns]
            UNIQUE[maintain_order: false, keep_strategy: First] BY Some(["customer_id"])
              simple π 5/5 ["contract_type", "churn", ... 3 other columns]
                Csv SCAN [data/raw/churn_raw.csv]
                PROJECT 5/15 COLUMNS
                ESTIMATED ROWS: 2478
```

**What Polars optimized:** Polars used projection pushdown to read only 5 of the 15 columns required for deduplication, filtering, and aggregation, reducing unnecessary processing and memory usage.

Polars identified that it only needed five columns:
- customer_id — remove duplicates.
- age — filter invalid ages.
- monthly_charges — filter invalid charges.
- contract_type — group customers.
- churn — calculate churn rates.

## 3. Model comparison

| Model | CV AUC (mean ± sd) | Time |
|---|---|---|
| Logistic regression | 0.8265 ± 0.0065 | 0.39 seconds |
| Gradient boosting | 0.7967 ± 0.0080 | 0.97 seconds |
| TabICL | 0.8345 ± 0.0022 | 102.52 seconds |

I would deploy logistic regression for the retention team. Although TabICL achieved the highest mean AUC of 0.8345, logistic regression achieved a comparable AUC of 0.8265 with a much shorter cross-validation runtime of 0.39 seconds versus 102.52 seconds. Logistic regression is also easier to interpret, allowing stakeholders to understand how customer characteristics relate to churn risk. Its low computational requirements make it inexpensive to deploy and easy to retrain as new customer data becomes available. Given the small difference in performance, logistic regression provides a   balance between performance, explainability, speed, and operational cost.

## 4. App

![A prediction](screenshots/prediction.png)
![The error message for bad input](screenshots/error.png)

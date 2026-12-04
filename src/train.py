import argparse, time, pathlib
import joblib
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold, cross_val_score
from cleaning import clean, load_raw

SEED=314
TEXT_COLUMNS=['gender','contract_type','payment_method','paperless_billing','internet_service','phone_service','online_security','tech_support']

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--skip-tabicl',action='store_true')
    parser.add_argument('--only-tabicl',action='store_true')
    args=parser.parse_args()
    df=clean(load_raw())
    X=df.drop('customer_id','churn').to_dummies(columns=TEXT_COLUMNS).to_pandas().astype(float)
    y=df['churn'].to_numpy()
    assert not X.isna().any().any()
    cv=StratifiedKFold(n_splits=3,shuffle=True,random_state=SEED)
    logistic=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000,random_state=SEED))
    models={'Logistic regression':logistic,'Gradient boosting':HistGradientBoostingClassifier(random_state=SEED)}
    if args.only_tabicl: models={}
    if not args.skip_tabicl:
        try:
            from tabicl import TabICLClassifier
            models['TabICL']=TabICLClassifier(random_state=SEED)
        except ImportError:
            print('TabICL unavailable; run it separately in Colab as instructed.',flush=True)
    for name,model in models.items():
        start=time.perf_counter()
        scores=cross_val_score(model,X,y,cv=cv,scoring='roc_auc',error_score='raise')
        print(f'{name}: {scores.mean():.4f} +/- {scores.std():.4f}; {time.perf_counter()-start:.2f} seconds; folds={scores}',flush=True)
        if name=='Logistic regression':
            model.fit(X,y)
            pathlib.Path('models').mkdir(exist_ok=True)
            joblib.dump({'model':model,'columns':list(X.columns)},'models/churn_model.joblib')

if __name__=='__main__': main()

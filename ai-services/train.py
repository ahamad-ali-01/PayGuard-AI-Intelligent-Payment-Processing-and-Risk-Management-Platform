import json
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,roc_auc_score,average_precision_score,confusion_matrix
FEATURES=['amount','frequency','hour','failed','device_change']
def dataset(n=6000):
    r=np.random.default_rng(42)
    x=pd.DataFrame(dict(amount=r.lognormal(6,1.4,n),frequency=r.poisson(3,n)+1,hour=r.integers(0,24,n),failed=r.poisson(.4,n),device_change=r.binomial(1,.1,n)))
    logit=-4+0.0004*x.amount+.25*x.frequency+.55*x.failed+1.1*x.device_change+.6*(x.hour<5)
    x['label']=r.binomial(1,1/(1+np.exp(-logit)))
    return x

def train(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    data=dataset();data.to_csv(out/'synthetic.csv',index=False)
    x,y=data[FEATURES],data.label
    xt,xh,yt,yh=train_test_split(x,y,test_size=.25,stratify=y,random_state=42)
    models={'logistic':make_pipeline(StandardScaler(),LogisticRegression(class_weight='balanced',random_state=42)), 'forest':RandomForestClassifier(n_estimators=100,min_samples_leaf=8,class_weight='balanced',random_state=42,n_jobs=1),'isolation':IsolationForest(random_state=42,contamination=.1)}
    results={}
    for name,m in models.items():
        if name=='isolation':
            m.fit(xt);s=-m.decision_function(xh);p=(s>0).astype(int)
        else:
            m.fit(xt,yt);s=m.predict_proba(xh)[:,1];p=(s>=.5).astype(int)
        results[name]=dict(accuracy=accuracy_score(yh,p),precision=precision_score(yh,p,zero_division=0),recall=recall_score(yh,p),f1=f1_score(yh,p),roc_auc=roc_auc_score(yh,s),pr_auc=average_precision_score(yh,s),confusion=confusion_matrix(yh,p).tolist())
    # Fixed logistic baseline; test set is not used for model selection.
    joblib.dump(models['logistic'],out/'model.joblib');(out/'metrics.json').write_text(json.dumps(results,indent=2));return results
if __name__=='__main__':
    import os
    train(os.getenv('MODEL_DIR',str(Path(__file__).parent/'artifacts')))

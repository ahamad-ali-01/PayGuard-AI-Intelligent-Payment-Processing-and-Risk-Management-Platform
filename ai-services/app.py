import os
from pathlib import Path
from functools import lru_cache
import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from train import FEATURES,train
app=FastAPI(title='PayGuard AI')
ROOT=Path(__file__).parent
class Risk(BaseModel):
    amount:float=Field(gt=0,le=1e16)
    frequency:int=Field(ge=0,le=10000)
    hour:int=Field(ge=0,le=23)
    failed:int=Field(ge=0,le=10000)
    device_change:int=Field(ge=0,le=1)
class Question(BaseModel):
    question:str=Field(min_length=1,max_length=1000)
@lru_cache
def model():
    p=Path(os.getenv('MODEL_DIR',str(ROOT/'artifacts')))
    if not (p/'model.joblib').exists(): train(p)
    return joblib.load(p/'model.joblib')
@app.get('/health')
def health():return {'status':'UP'}
@app.post('/risk')
def risk(r:Risk):
    x=pd.DataFrame([r.model_dump()])[FEATURES]
    score=float(model().predict_proba(x)[0,1]); indicators=[]
    if r.amount>3000:indicators.append('High simulated amount')
    if r.failed>=2:indicators.append('Repeated failures')
    if r.device_change:indicators.append('Device change')
    return {'score':score,'review':score>=.5,'indicators':indicators,'model':'logistic-v1-synthetic'}
@lru_cache
def corpus():
    paths=sorted((ROOT/'policies').glob('*.txt'));docs=[p.read_text().strip() for p in paths];v=TfidfVectorizer(stop_words='english');return paths,docs,v,v.fit_transform(docs)
@app.post('/support')
def support(q:Question):
    paths,docs,v,m=corpus();scores=cosine_similarity(v.transform([q.question]),m)[0];i=int(scores.argmax())
    if scores[i]<.12:return {'answer':'I cannot verify that from platform policies. Please open a support ticket.','sources':[],'mode':'local-retrieval','escalate':True}
    if os.getenv('AI_MODE')=='bedrock':
        from aws_adapter import answer
        return answer(q.question,docs[i],paths[i].name)
    return {'answer':docs[i],'sources':[paths[i].name],'mode':'local-retrieval','escalate':False}

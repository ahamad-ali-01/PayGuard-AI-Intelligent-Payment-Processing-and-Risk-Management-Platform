from fastapi.testclient import TestClient
from app import app
from train import dataset
client=TestClient(app)
def test_dataset_reproducible():assert dataset(50).equals(dataset(50))
def test_risk():
    r=client.post('/risk',json=dict(amount=100,frequency=1,hour=12,failed=0,device_change=0));assert r.status_code==200;assert 0<=r.json()['score']<=1
def test_invalid_risk():assert client.post('/risk',json=dict(amount=-1,frequency=1,hour=12,failed=0,device_change=0)).status_code==422
def test_refund_policy():
    r=client.post('/support',json={'question':'partial refunds'}).json();assert 'refunds.txt' in r['sources'];assert not r['escalate']
def test_unknown():assert client.post('/support',json={'question':'astronomy galaxy'}).json()['escalate']

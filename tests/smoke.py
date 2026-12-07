"""Run against a started compose stack; uses unique synthetic accounts."""
import uuid,urllib.request,json,urllib.error,concurrent.futures,os
base=os.getenv('BASE_URL','http://localhost:3000')+'/api'
def request(path,body=None,token=None,key=None,expected=200):
    headers={'Content-Type':'application/json'}
    if token:headers['Authorization']='Bearer '+token
    if key:headers['Idempotency-Key']=key
    req=urllib.request.Request(base+path,data=None if body is None else json.dumps(body).encode(),headers=headers)
    try:
        with urllib.request.urlopen(req,timeout=30) as r:assert r.status==expected;return json.load(r)
    except urllib.error.HTTPError as e:assert e.code==expected,(e.code,e.read());return None
def account():
    c={'email':f'{uuid.uuid4()}@example.test','password':str(uuid.uuid4())};request('/auth/register',c,expected=201);return request('/auth/login',c)['token']
a,b=account(),account();key=str(uuid.uuid4());body={'amount':'100.00','currency':'INR','method':'SIM_UPI'}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    results=list(pool.map(lambda _:request('/payments',body,a,key),range(3)))
p=results[0]['id'];assert all(r['id']==p for r in results)
request('/payments/'+p,token=b,expected=404);request('/admin/summary',token=a,expected=403)
request(f'/payments/{p}/actions/capture',{},a,expected=409)
request(f'/payments/{p}/actions/authorize',{},a);request(f'/payments/{p}/actions/capture',{},a)
rkey=str(uuid.uuid4());request(f'/payments/{p}/refunds',{'amount':25},a,rkey);r=request(f'/payments/{p}/refunds',{'amount':25},a,rkey);assert float(r['refunded'])==25
request(f'/payments/{p}/refunds',{'amount':76},a,str(uuid.uuid4()),409)
r=request(f'/payments/{p}/refunds',{'amount':75},a,str(uuid.uuid4()));assert r['status']=='REFUNDED'
print('Integration smoke checks passed')

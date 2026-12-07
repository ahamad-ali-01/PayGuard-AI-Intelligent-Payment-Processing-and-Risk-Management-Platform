import http from 'k6/http';import {check} from 'k6';
export const options={vus:5,duration:'30s',thresholds:{http_req_failed:['rate<0.01']},summaryTrendStats:['avg','p(50)','p(95)','p(99)','max']};
export default function(){const r=http.get(`${__ENV.BASE_URL||'http://localhost:3000'}/api/payments`,{headers:{Authorization:`Bearer ${__ENV.TOKEN}`}});check(r,{'HTTP 200':r=>r.status===200});}

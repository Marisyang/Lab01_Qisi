"""Run against local backend. Saves raw responses and measurements; no invented metrics."""
import argparse,json,time,csv
from pathlib import Path
import httpx

parser=argparse.ArgumentParser()
parser.add_argument('--mode',choices=['rule','llm'],required=True)
args=parser.parse_args()
url='http://127.0.0.1:8000'
question='用生活例子解释什么是收敛。'
out=Path(__file__).parent/'results';out.mkdir(exist_ok=True)
rows=[]
with httpx.Client(base_url=url,timeout=180) as c:
    status=c.get('/api/llm/status').json()
    print('STATUS',json.dumps(status,ensure_ascii=False))
    for t in ([0.7] if args.mode=='rule' else [0.2,0.9]):
        for n in range(1,4):
            start=time.perf_counter()
            try:
                r=c.post('/api/chat',json={'message':question,'temperature':t})
                data=r.json()
                row={'mode':args.mode,'temperature':t,'run':n,'http_status':r.status_code,'client_elapsed_seconds':round(time.perf_counter()-start,6),**data}
            except Exception as e:
                row={'mode':args.mode,'temperature':t,'run':n,'error':str(e)}
            row['expected_source_ok']=row.get('source')==args.mode
            rows.append(row)
            print(json.dumps(row,ensure_ascii=False))
    r=c.post('/api/chat',json={'message':'   '})
    checks={'status':status,'empty_status':r.status_code,'empty_body':r.json()}
    print('EMPTY',r.status_code,r.text)
(out/f'{args.mode}.json').write_text(json.dumps({'question':question,'checks':checks,'runs':rows},ensure_ascii=False,indent=2),encoding='utf-8')
fields=['mode','temperature','run','http_status','source','model','expected_source_ok','first_text_seconds','elapsed_seconds','client_elapsed_seconds','reply_length','last_error','reply','error']
with (out/f'{args.mode}.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
print('Saved:',out)

"""AC-003. Bounded synthetic load, independent readback and compensating resume.
Run in a fresh lab. For diagnostics inspect Alloy logs and the JSON report.
"""
import base64, json, os, secrets, subprocess, sys, time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import build_opener, ProxyHandler, Request

http = build_opener(ProxyHandler({}))
run = secrets.token_hex(8)
auth = base64.b64encode(('admin:'+os.environ['GF_SECURITY_ADMIN_PASSWORD']).encode()).decode()
rows = []
resource = {'attributes':[{'key':'service.name','value':{'stringValue':'tiles'}}]}

def request(path, data=None):
    if data is None:
        req = Request('http://127.0.0.1:3000/api/datasources/proxy/uid/'+path,
                      headers={'Authorization':'Basic '+auth,'Accept':'application/json'})
    else:
        req = Request('http://127.0.0.1:4318/v1/'+path,json.dumps(data).encode(),
                      {'Content-Type':'application/json'})
    with http.open(req,timeout=4) as response:
        return json.loads(response.read() or '{}')

def emit(i):
    t = time.time_ns()
    trace = run+format(i,'016x')
    logs = [{'timeUnixNano':str(t+j),'traceId':trace,'spanId':trace[16:],
             'body':{'stringValue':f'{run}/{i}/{j} '+('x'*(80 if j%2 else 2048))}}
            for j in range(20)]
    spans = [{'traceId':trace,'spanId':trace[16:],'name':'tile.batch',
              'startTimeUnixNano':str(t-1000000),'endTimeUnixNano':str(t)}]
    metrics = [{'name':'tile_progress','gauge':{'dataPoints':[{'timeUnixNano':str(t),'asDouble':i}]}}]
    for key,items in [('Logs',logs),('Spans',spans),('Metrics',metrics)]:
        path = 'traces' if key=='Spans' else key.lower()
        result = request(path,{'resource'+key:[{'resource':resource,'scope'+key:[{('logRecords' if key=='Logs' else key.lower()):items}]}]})
        if any(int(v) for k,v in result.get('partialSuccess',{}).items() if k.startswith('rejected')):
            raise RuntimeError(result)

def progress():
    values = request('metrics/api/v1/query?query=tile_progress')['data']['result']
    return int(float(values[0]['value'][1])) if values else None

def read_logs():
    args = urlencode({'query':'{service_name="tiles"} |= "'+run+'/"','limit':2000,'since':'10m'})
    streams = request('logs/loki/api/v1/query_range?'+args)['data']['result']
    return [v[1].split()[0] for s in streams for v in s['values']]

def pause(state):
    subprocess.run(['docker','compose','pause' if state else 'unpause','loki'],check=True)

def stats():
    raw = subprocess.check_output(['docker','stats','--no-stream','--format','{{json .}}',
              *subprocess.check_output(['docker','compose','ps','-q'],text=True).split()],text=True)
    return [json.loads(line) for line in raw.splitlines()]
def main():
    for attempt in range(90):
        try:
            if len(request('metrics/api/v1/query?query=vector(1)')['data']['result']) and not read_logs():
                break
        except Exception as exc:
            print(exc)
            time.sleep(1)
    else:
        raise RuntimeError('Check Grafana provisioning and backend readiness')
    # Allow ingesters to join their rings on a cold start.
    time.sleep(20)
    samples = []
    i = 0
    for phase,seconds in [('baseline',6),('stall',12),('recovery',12)]:
        before = stats()
        if phase=='stall':
            pause(True)
        try:
            start = time.monotonic()
            for tick in range(seconds):
                i += 1
                emit(i)
                time.sleep(max(0,start+tick+0.7-time.monotonic()))
                seen = progress()
                count = None if phase=='stall' else len(set(read_logs()))
                rows.append([phase,i,seen,count,round(time.monotonic()-start,3)])
                print(rows[-1],flush=True)
                time.sleep(max(0,start+tick+1-time.monotonic()))
        finally:
            if phase=='stall':
                pause(False)
        samples.append([phase,before,stats()])
    ids = read_logs()
    expected = {f'{run}/{k}/{j}' for k in range(1,i+1) for j in range(20)}
    found = []
    for k in range(1,i+1):
        try:
            if request('traces/api/traces/'+run+format(k,'016x')):
                found.append(k)
        except Exception as exc:
            print(k,exc)
    report = dict(run=run,rows=rows,samples=samples,trace_batches=found,
                  missing=sorted(expected-set(ids)),duplicates=len(ids)-len(set(ids)),
                  unexpected=sorted(set(ids)-expected))
    Path('report.json').write_text(json.dumps(report,indent=2))
    print('Traces',len(found),'unique logs',len(set(ids)))
    if set(ids)!=expected or len(ids)!=len(expected) or len(found)!=i or any(r[1]!=r[2] for r in rows):
        sys.exit(1)

if __name__=='__main__':
    main()

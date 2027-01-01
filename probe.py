import json, os, sys, base64, re, time, urllib.parse
try:
    import requests
    requests.packages.urllib3.disable_warnings()
except Exception as e:
    print('no requests', e); sys.exit(1)

def sub(s):
    if isinstance(s, str):
        for k, v in os.environ.items():
            s = s.replace('{{'+k+'}}', v)
        return s
    if isinstance(s, dict):
        return {sub(k): sub(v) for k, v in s.items()}
    if isinstance(s, list):
        return [sub(x) for x in s]
    return s

tasks = sub(json.load(open(sys.argv[1] if len(sys.argv)>1 else 'probe_tasks.json')))
out = []
for t in tasks:
    name = t.get('name', t.get('url',''))
    try:
        sess = requests.Session()
        sess.headers.update(t.get('headers', {}))
        sess.headers.setdefault('User-Agent', 'Mozilla/5.0')
        method = t.get('method','GET').upper()
        url = t['url']
        data = t.get('data')
        js = t.get('json')
        r = sess.request(method, url, data=data, json=js, verify=False, timeout=t.get('timeout',25), allow_redirects=t.get('allow_redirects', False))
        body = r.text
        res = {'name': name, 'status': r.status_code, 'len': len(r.content), 'location': r.headers.get('location'), 'url': r.url,
               'cookies': sorted(sess.cookies.keys()), 'body_head': body[:300]}
        # regex extracts
        for ex in t.get('extract', []):
            m = re.search(ex['regex'], body, re.S|re.I)
            if m:
                res.setdefault('extracts', {})[ex.get('name', ex['regex'])] = m.group(1) if m.groups() else m.group(0)
        if t.get('save_body'):
            res['body'] = base64.b64encode(r.content).decode()
        if t.get('then'):
            # follow-up request using extracted values
            pass
        out.append(res)
        print(json.dumps({k:v for k,v in res.items() if k!='body'}), flush=True)
    except Exception as e:
        out.append({'name': name, 'error': repr(e)})
        print(json.dumps({'name': name, 'error': repr(e)}), flush=True)
json.dump(out, open('probe_out.json','w'), indent=1)

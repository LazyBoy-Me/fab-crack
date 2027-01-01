import json, os, sys, urllib.request
import extract_reliable2 as E

BASE='https://d.fabrilife.com'
def probe():
    r=urllib.request.Request(BASE+'/api/session/properties', headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(r, timeout=25) as resp:
        data=resp.read()
        print('PROBE_OK', resp.status, len(data), flush=True)

if __name__=='__main__':
    try:
        probe()
    except Exception as e:
        print('PROBE_FAIL', repr(e), flush=True)
        sys.exit(1)
    tasks=json.load(open('tasks.json'))
    out={}
    if os.path.exists('humans_gh.json'):
        try: out=json.load(open('humans_gh.json'))
        except Exception: out={}
    for t in tasks:
        label=t['label']
        if out.get(label) and len(out[label])==t.get('length', len(out[label])):
            print('SKIP', label, flush=True); continue
        try:
            s=E.extract_str(t['expr'], label, length=t.get('length'), verify=True)
        except Exception as e:
            print('ERR', label, repr(e), flush=True); s=None
        out[label]=s
        json.dump(out, open('humans_gh.json','w'), indent=1)
        print('GOT', label, repr(s), flush=True)
    print('ALL_DONE', json.dumps(out), flush=True)

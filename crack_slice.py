import sys, os, json, time, multiprocessing as mp, bcrypt

def run_slice(args):
    targets, wl, shard, total, w = args
    workers = int(os.environ.get('WORKERS', os.cpu_count() or 2))
    stride = total * workers
    offset = shard * workers + w
    H = [(t['label'], t['hash'].encode(), t['salt'].encode()) for t in targets]
    t0 = time.time(); n = 0; found = False
    for i, line in enumerate(open(wl, 'rb')):
        if i % stride != offset:
            continue
        pw = line.rstrip(b'\r\n')
        if not pw or len(pw) > 200:
            continue
        n += 1
        for label, hb, sb in H:
            try:
                if bcrypt.checkpw(sb + pw, hb):
                    txt = pw.decode('utf-8', 'ignore')
                    with open('found.txt', 'a') as f:
                        f.write('label=%s pw=%s\n' % (label, txt))
                    print('SHARD_FOUND label=%s shard=%d w=%d n=%d' % (label, shard, w, n), flush=True)
                    found = True
            except Exception:
                pass
        if n % 5000 == 0:
            print('progress shard=%d w=%d n=%d %.0fs' % (shard, w, n, time.time()-t0), flush=True)
    print('worker done shard=%d w=%d n=%d %.0fs' % (shard, w, n, time.time()-t0), flush=True)
    return found

if __name__ == '__main__':
    targets = json.loads(sys.argv[1])
    wl, shard, total = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    workers = int(os.environ.get('WORKERS', os.cpu_count() or 2))
    print('shard=%d workers=%d targets=%s' % (shard, workers, [t['label'] for t in targets]), flush=True)
    tasks = [(targets, wl, shard, total, w) for w in range(workers)]
    with mp.Pool(workers) as p:
        res = p.map(run_slice, tasks)
    print('SHARD_DONE', shard, 'found=', any(res), flush=True)

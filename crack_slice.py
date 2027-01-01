import sys, os, time, multiprocessing as mp, bcrypt

def run_slice(args):
    h, s, wl, shard, total, w = args
    stride = total * 2
    offset = shard * 2 + w
    hb = h.encode(); sb = s.encode()
    t0 = time.time(); n = 0
    for i, line in enumerate(open(wl, 'rb')):
        if i % stride != offset:
            continue
        pw = line.rstrip(b'\r\n')
        if not pw or len(pw) > 200:
            continue
        n += 1
        try:
            if bcrypt.checkpw(sb + pw, hb):
                txt = pw.decode('utf-8', 'ignore')
                with open('found.txt', 'a') as f:
                    f.write(txt + '\n')
                print('SHARD_FOUND shard=%d w=%d n=%d' % (shard, w, n), flush=True)
                return True
        except Exception:
            pass
        if n % 5000 == 0:
            print('progress shard=%d w=%d n=%d %.0fs' % (shard, w, n, time.time()-t0), flush=True)
    print('worker done shard=%d w=%d n=%d %.0fs' % (shard, w, n, time.time()-t0), flush=True)
    return False

if __name__ == '__main__':
    h, s, wl, shard, total = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    tasks = [(h, s, wl, shard, total, w) for w in range(2)]
    with mp.Pool(2) as p:
        res = p.map(run_slice, tasks)
    print('SHARD_DONE', shard, 'found=', any(res), flush=True)

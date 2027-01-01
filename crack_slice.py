import sys, os, multiprocessing as mp, bcrypt

def work(args):
    h, s, wl, shard, total, w = args
    stride = total * w
    offset = shard * w + w_idx if False else shard * 2 + args[5]
    return None

def run_slice(args):
    h, s, wl, shard, total, w = args
    stride = total * 2
    offset = shard * 2 + w
    hb = h.encode(); sb = s.encode()
    for i, line in enumerate(open(wl, 'rb')):
        if i % stride != offset:
            continue
        pw = line.rstrip(b'\r\n')
        if not pw or len(pw) > 200:
            continue
        try:
            if bcrypt.checkpw(sb + pw, hb):
                txt = pw.decode('utf-8', 'ignore')
                print('FOUND:' + txt, flush=True)
                with open('found.txt', 'a') as f:
                    f.write(txt + '\n')
                return True
        except Exception:
            pass
    return False

if __name__ == '__main__':
    h, s, wl, shard, total = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    tasks = [(h, s, wl, shard, total, w) for w in range(2)]
    with mp.Pool(2) as p:
        res = p.map(run_slice, tasks)
    print('SHARD_DONE', shard, 'found=', any(res), flush=True)

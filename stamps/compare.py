"""Both readings of the same boxes: compare.py test|dev|fresh|fresh2 <stamps.bin or net.pt> <sure from, …> <medic-rx> [v].

`fresh` was never read by MedicRx, so there it's the new reader alone. A stamps.bin needs numpy and Pillow, and torch for read.py."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [sys.argv[4] + "/tools/stamps", HERE + "/harness"]
import numpy as np, torch
from PIL import Image
import read as R
from table import day, show
torch.set_num_threads(1)
s, model, TH, verbose = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(",")], len(sys.argv) > 5
if model.endswith(".bin"):
    import export; letters, layers = export.load(model); net = lambda x: torch.from_numpy(export.run(layers, x[0, 0].numpy()).astype(np.float32))[None]
    R.letters = letters; R.decode = lambda o: export.text(letters, o.numpy())   # with the letters the file has
else:
    from net import Net; net = Net(); net.load_state_dict(torch.load(model)); net.eval()
T = json.load(open(HERE + "/today.json")); today = []; mine = {t: [] for t in TH}; both = {t: [] for t in TH}; t0 = time.time(); mixed = {t: [0] * 5 for t in TH}
heads = lambda ws: sum(bool(R.HEAD.match(x[5].strip().upper())) for x in ws)
for k, b in json.load(open(f"{HERE}/{s}/boxes.json")).items():
    o = T.get(f"{s}-{k}") or dict(lot="", date="", words=[b["words"]]); tl, td = o["lot"].replace("O", "0"), o["date"]; D, L = day(b["date"]), b["lot"]
    today.append((s, b["style"], tl == L, bool(tl), td == D, bool(td)))
    g = np.asarray(Image.open(f"{HERE}/{s}/{k}.jpg").convert("L"), np.float32) / 255
    r = R.read(net, g, max(o["words"], key=lambda w: heads(w) * 100 + len(w), default=[])); l, ls = r["lot"]; d, ds = r["date"]; d = R.date(d) if d else ""
    for t in TH:
        ml, md = l if ls >= t else "", d if ds >= t else ""; cl, cd = ml or tl, md or td
        mine[t].append((s, b["style"], ml == L, bool(ml), md == D, bool(md))); both[t].append((s, b["style"], cl == L, bool(cl), cd == D, bool(cd)))
        m = mixed[t]; q = "Q" in L; m[0] += q; m[1] += q and ml == L; m[2] += not q; m[3] += not q and ml == L; m[4] += bool(ml) and ml != L and ml.replace("Q", "0") == L.replace("Q", "0")
    if verbose and (l != L or d != D): print(k, b["style"], "|", L, D, "| today", tl, td, "| new", l, f"{ls:.2f}", d, f"{ds:.2f}", "| words", heads(max(o["words"], key=len, default=[])))
if s in ("test", "dev"): show(today, "MedicRx today")
for t in TH:
    show(mine[t], f"new reader, sure from {t}"); m = mixed[t]; print(f"lots with a Q right: {m[1]} of {m[0]}; without: {m[3]} of {m[2]}; shown with a Q and a 0 mixed up: {m[4]}")
    if s in ("test", "dev"): show(both[t], f"new reader from {t} sure, else today's")
print(f"{(time.time() - t0) / len(mine[TH[0]]):.2f} s a box")

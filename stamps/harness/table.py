"""Puts the logs together: today.json (what the app shows for each box, and where ML Kit found words) and a table."""
import calendar, collections, glob, json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONTH = {"JA": 1, "0C": 10}
def day(s):
    """The date a box's text means, as the app writes it."""
    a, b = (s.split("-") if "-" in s else s.split("/")[::-1]); m = MONTH.get(b) or int(b)
    return f"{a}-{m:02d}-{calendar.monthrange(int(a), m)[1]}"
def show(rows, name):
    """rows: (set, style, lot right?, lot shown?, date right?, date shown?)"""
    t = collections.OrderedDict()
    for s, style, lr, ls, dr, ds in rows:
        for k in ((s, style), (s, "ALL")):
            c = t.setdefault(k, [0] * 6); c[0] += 1; c[1] += lr and dr; c[2] += lr; c[3] += ls and not lr; c[4] += dr; c[5] += ds and not dr
    print(f"{name}\n{'':22}boxes  both right  lot right  lot wrong  date right  date wrong")
    for (s, k), c in sorted(t.items(), key=lambda x: (x[0][0], x[0][1] == "ALL")): print(f"{s + ' ' + k:22}{c[0]:5}{c[1]:12}{c[2]:11}{c[3]:11}{c[4]:12}{c[5]:12}")
if __name__ == "__main__":
    out = {}
    for f in glob.glob(sys.argv[1] + "/[0-9]*.txt"):
        name = None; words = []; reads = []
        for l in open(f, errors="replace"):
            l = l.rstrip("\n").split("Bench   : ")[-1].split("Bench: ")[-1]
            if l.startswith("START "): name = l[6:-4]; words = []; reads = []
            elif l.startswith("WORDS "): words.append([(*map(float, p.split(",", 5)[:5]), p.split(",", 5)[5]) for p in l[6:].split(";") if p.count(",") >= 5])
            elif l.startswith("READS "): reads.append(l[6:])
            elif l.startswith("DONE "):
                _, lot, date, how, n = l.split("|"); out[name] = dict(lot=lot, date=date, how=how, pictures=int(n), words=words, reads=reads)
    json.dump(out, open("today.json", "w"), indent=0)
    rows = []
    for s in ("test", "dev"):
        for n, b in json.load(open(f"{HERE}/{s}/boxes.json")).items():
            o = out.get(f"{s}-{n}")
            if o is None: print("not read:", s, n); continue
            rows.append((s, b["style"], o["lot"].replace("O", "0") == b["lot"], bool(o["lot"]), o["date"] == day(b["date"]), bool(o["date"])))
    show(rows, "MedicRx today")

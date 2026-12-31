"""Both readings of the same boxes: compare.py test|dev <net.pt> <sure from, …> <medic-rx> [v]. Needs torch."""
import json,os,sys,time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[sys.argv[4]+"/tools/stamps",HERE+"/harness"]
import numpy as np,torch; from PIL import Image
from net import Net; import read as R; from table import show,day
torch.set_num_threads(1)
s=sys.argv[1]; TH=[float(x) for x in sys.argv[3].split(',')]; verbose=len(sys.argv)>5
T=json.load(open(HERE+'/today.json')); B=json.load(open(f'{HERE}/{s}/boxes.json'))
n=Net(); n.load_state_dict(torch.load(sys.argv[2])); n.eval()
today=[];mine={t:[] for t in TH};combo={t:[] for t in TH};t0=time.time();out={}
for k,b in B.items():
    o=T.get(f'{s}-{k}'); 
    if not o: print('missing',k); continue
    tl,td=o['lot'].replace('O','0'),o['date']; D=day(b['date']); L=b['lot']
    today.append((s,b['style'],tl==L,bool(tl),td==D,bool(td)))
    g=np.asarray(Image.open(f'{HERE}/{s}/{k}.jpg').convert('L'),np.float32)/255
    ws=max(o['words'],key=lambda w:sum(bool(R.HEAD.match(x[5].strip().upper())) for x in w)*100+len(w),default=[])
    r=R.read(n,g,ws); l,ls=r['lot']; d,ds=r['date']; d=R.date(d) if d else ''
    for t in TH:
        ml=l if ls>=t else ''; md=d if ds>=t else ''
        mine[t].append((s,b['style'],ml==L,bool(ml),md==D,bool(md)))
        cl=ml or tl; cd=md or td; combo[t].append((s,b['style'],cl==L,bool(cl),cd==D,bool(cd)))
    out[k]=(b,tl,td,r)
    if verbose and (l!=L or d!=D): print(k,b['style'],'|',L,D,'| today',tl,td,'| mine',l,f'{ls:.2f}',d,f'{ds:.2f}','| heads',sum(bool(R.HEAD.match(x[5].strip().upper())) for x in ws),len(ws),[(a,round(c,2)) for a,c in r['all']][:6])
show(today,'MedicRx today')
for t in TH: show(mine[t],f'reader, sure from {t}'); show(combo[t],f'reader first, else today, {t}')
print(f'{(time.time()-t0)/len(today):.2f} s a box')

import json,glob,random,os
S=os.path.dirname(os.path.abspath(__file__)); R=S+'/results/test'
lab={int(k):v for k,v in json.load(open(S+'/data/key/labels.json')).items()}
def load(arm):
    out={}
    for f in glob.glob(f'{R}/{arm}_b*.json'):
        if arm=='B' and 'b05' in f: continue
        for x in json.load(open(f)): out[int(x['id'])]=x
    return out
A=load('A'); B=load('B')
b05={int(x['id']) for x in json.load(open(S+'/data/inputs/test_b05.json'))}
ids=sorted(i for i in A if i in B and i not in b05)
c1,c2=json.load(open(R+'/code_1.json')),json.load(open(R+'/code_2.json')); c3=json.load(open(R+'/code_3.json'))
code={int(k):(c1[k] if c1[k]==c2[k] else c3[k]) for k in c1}
pos=[i for i in ids if lab[i]['label']=='POSITIVE']; neg=[i for i in ids if lab[i]['label']=='NEGATIVE']
cls={c:[i for i in neg if code[i]==c] for c in 'RPO'}
def r0(M,S_): return sum(1-M[i]['novel'] for i in S_)/len(S_)
def bacc(M,ps,ns): return (sum(M[i]['novel'] for i in ps)/len(ps)+r0(M,ns))/2
def auc(M,ps,ns):
    s=0
    for p in ps:
        for n in ns: s+= 1 if M[p]['p_novel']>M[n]['p_novel'] else (0.5 if M[p]['p_novel']==M[n]['p_novel'] else 0)
    return s/len(ps)/len(ns)
def did(ps,Rs): return (r0(B,Rs)-r0(A,Rs))-(r0(B,ps)-r0(A,ps))
def matched(ps,Rs):
    # threshold on B p_novel so B's 0-rate on positives equals A's
    target=r0(A,ps); vals=sorted(set(B[i]['p_novel'] for i in ids))
    best=None
    for t in [v+1e-9 for v in vals]+[min(vals)-1e-9]:
        rp=sum(B[i]['p_novel']<t for i in ps)/len(ps)
        if best is None or abs(rp-target)<abs(best[1]-target): best=(t,rp)
    t=best[0]; return sum(B[i]['p_novel']<t for i in Rs)/len(Rs)-r0(A,Rs), best[1], target
def boot(fn,n=10000,seed=1):
    rng=random.Random(seed); v=[]
    for _ in range(n):
        ps=[rng.choice(pos) for _ in pos]; ns=[rng.choice(neg) for _ in neg]
        try: v.append(fn(ps,ns))
        except ZeroDivisionError: pass
    v.sort(); return v[int(.025*len(v))],v[int(.975*len(v))]
res={}
res['n']=dict(items=len(ids),pos=len(pos),neg=len(neg),R=len(cls['R']),P=len(cls['P']),O=len(cls['O']))
res['rate0']={arm:{g:round(r0(M,S_),3) for g,S_ in [('pos',pos),('neg',neg),('R',cls['R']),('P',cls['P']),('O',cls['O'])]} for arm,M in [('A',A),('B',B)]}
res['bacc']={'A':round(bacc(A,pos,neg),3),'B':round(bacc(B,pos,neg),3)}
res['H1_diff']=round(res['bacc']['B']-res['bacc']['A'],3); res['H1_CI']=[round(x,3) for x in boot(lambda ps,ns: bacc(B,ps,ns)-bacc(A,ps,ns))]
Rs=lambda ns:[i for i in ns if code[i]=='R']
res['H2_DiD']=round(did(pos,cls['R']),3); res['H2_CI']=[round(x,3) for x in boot(lambda ps,ns: did(ps,Rs(ns)))]
res['H3_gain']={c:round(r0(B,cls[c])-r0(A,cls[c]),3) for c in 'RPO'}
res['H3_R_minus_O_CI']=[round(x,3) for x in boot(lambda ps,ns:(r0(B,Rs(ns))-r0(A,Rs(ns)))-(r0(B,[i for i in ns if code[i]=='O'])-r0(A,[i for i in ns if code[i]=='O'])),n=4000)]
res['S1_auc']={'A':round(auc(A,pos,neg),3),'B':round(auc(B,pos,neg),3)}
res['S1_CI']=[round(x,3) for x in boot(lambda ps,ns: auc(B,ps,ns)-auc(A,ps,ns),n=2000)]
m=matched(pos,cls['R']); res['S2']=dict(diff_R=round(m[0],3),B_pos0=round(m[1],3),A_pos0=round(m[2],3))
res['S2_CI']=[round(x,3) for x in boot(lambda ps,ns: matched(ps,Rs(ns))[0],n=2000)]
print(json.dumps(res,indent=1)); json.dump(res,open(S+'/results/analysis.json','w'),indent=1)

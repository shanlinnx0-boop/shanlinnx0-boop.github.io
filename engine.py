"""Offline, deterministic evidence and expectations checks. Python 3.9+."""
import argparse,csv,datetime,hashlib,json,math,statistics
from model import ROOT,I,estimate
def read(file):
    return json.loads((ROOT/file).read_text(encoding='utf-8'))
facts=read('facts.json')
sources=read('sources.json')
def verify():
    for name,lock in read('locks.json').items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=lock:
            raise ValueError('Inspect changes before re-locking '+name)
    for f in facts:
        assert f['accn'].replace('-','') in sources[f['source']]['url']
def lookup(t,k,p,naive=False):
    if t=='CRCL' and k=='sales':raise LookupError('Specify gross, other or reserve')
    year='20'+p[:2]
    start={'Q':year+'-07-01','Y':year+'-01-01','S':None}[p[2]]
    matches=[r for r in facts if r['ticker']==t and r['metric']==k and
             r['unit']==('shares' if k=='shares' else 'USD') and
             (naive or (r.get('start')==start and r['end']==year+'-09-30'))]
    if not matches or (not naive and len(matches)!=1):raise LookupError((t,k,p))
    return matches[-1]['val']/1e6,matches[-1]['source']
rules={'fcf':{'cfo':1,'capex':-1},'wc':{'ar':-1,'inv':-1,'ca':-1,'ap':1,'adv':1},
       'pre_wc':{'fcf':1,'wc':-1},'less_adv':{'fcf':1,'adv':-1},'reserve':{'gross':1,'other':-1}}
def query(t,k,p,naive=False):
    if k not in rules:return lookup(t,k,p,naive)
    if (k=='reserve' and t!='CRCL') or (k in ('wc','pre_wc') and t!='GEV'): raise LookupError(k)
    parts=[(query(t,i,p,naive),sign) for i,sign in rules[k].items()]
    if len({x[1] for x,s in parts})!=1:raise ValueError('Mixed filings')
    return round(sum(x[0]*s for x,s in parts),6),parts[0][0][1]
def run_eval(responses=None):
    rows=[]
    for n,t,k,p,ref,gold in read('cases.json'):
        scores=[]
        for naive in [True,False]:
            try:v,source=query(t,k,p,naive)
            except LookupError:v,source=None,None
            if naive and responses is not None:
                ans=responses.get(str(n),{})
                v,source=ans.get('value','missing'),ans.get('source')
            ok=(gold is None and v is None and source is None) or (gold is not None and source==ref and isinstance(v,(float,int)) and math.isclose(gold,v,rel_tol=0,abs_tol=1e-5))
            scores.extend([v,source,ok])
        rows.append([n,t,k,p,gold,ref]+scores)
    print('Exact value & filing, or correct abstention:',sum(r[8] for r in rows),'control /',sum(r[11] for r in rows),'scoped /',len(rows),'total')
    path=ROOT/('external.csv' if responses is not None else 'results.csv')
    with path.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('id issuer metric period gold ref control control_ref control_pass scoped scoped_ref scoped_pass'.split())
        w.writerows(rows)
    return rows
def audit():
    verify()
    for k in ['shares','nci','cash','debt']:
        val=query('GEV',k,'26S')[0]
        assert math.isclose(val if k=='shares' else val/1000,I['minority' if k=='nci' else k])
    for c in I['cases']:
        out=estimate(c)
        assert abs(estimate(c,margin=out['implied'])['fair']-I['price'])<1e-6
        assert abs(sum(r['funding'] for r in out['rows'])+I['cases'][c]['release'])<1e-8
        print(c, 'USD %.2f | required margin %.2f%%'%(out['fair'],100*out['implied']))
    for t in ['GEV','VRT']:
        print(t,'9M 2026 USD m',[(k,query(t,k,'26Y')[0]) for k in ('fcf','adv','less_adv')])
    g=read('guidance.json')
    print('FY26 Q2 to Q3 midpoint changes, USD bn or points')
    for k in g['G2']:print(k,statistics.mean(g['G2'][k])-statistics.mean(g['G4'][k]))
    print('G3 challenge: FY27 FCF may exceed EBITDA. If inherited advances roll, USD %.2f vs %.2f.'%(estimate(release=0)['fair'],estimate()['fair']))
    print('If the mature margin reaches 25%%, USD %.2f. Recheck margin evidence first.'%estimate(margin=.25)['fair'])
    assert all(r[-1] for r in run_eval())
def journal(args):
    fp=ROOT/'decision_log.jsonl'
    history=[json.loads(l) for l in fp.read_text().splitlines()]
    if args.note:
        if not args.ref or not args.ref.startswith('https://'):raise ValueError('Provide an HTTPS evidence URL with --ref')
        new=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),prior=history[-1]['at'],note=args.note,ref=args.ref,inputs=I,base=estimate()['fair'])
        with fp.open('a') as f:f.write(json.dumps(new)+'\n')
        history.append(new)
    print(json.dumps(history[-1],indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',nargs='?',choices=['audit','journal','score'],default='audit')
    parser.add_argument('--note');parser.add_argument('--ref');parser.add_argument('--answers')
    args=parser.parse_args()
    if args.mode=='journal':journal(args)
    elif args.mode=='score':
        verify()
        run_eval(json.loads(open(args.answers).read()))
    else:audit()

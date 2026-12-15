"""Year-end 2026 approximation. Billions USD except price and shares (millions)."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
I=json.loads((ROOT/'inputs.json').read_text())

def estimate(case='Base', inputs=I, **override):
    a=inputs
    p={**a['cases'][case],**override}
    w,g=p['wacc'],p['g']
    if not 0<=g<min(w,a['roic']) or a['shares']<=a['retired']:
        raise ValueError('Require 0 ≤ g < both WACC and ROIC, positive shares')
    shares=a['shares']-a['retired']
    bridge=a['cash']-a['restricted']-a['debt']-a['minority']+a['stub']-a['dividend']-a['retired']*a['buyback_px']/1000
    ev=a['price']*shares/1000-bridge
    sales=a['sales26']
    rows=[]
    for t in range(1,11):
        last=sales
        if t<=3:
            s=a['segments'][t-1]
            sales=sum(s[:4])*(1+p['pace'])**t
            margin=(sum(s[i]*s[i+4] for i in range(3))+s[7])/sum(s[:4])+p['shift']
            anchor=margin
        else:
            sales*=1+a['tail'][t-4]
            margin=anchor+(p['margin']-anchor)*min(1,(t-3)/4)
        ebitda=sales*margin
        nopat=(ebitda-sales*a['da'])*(1-a['tax'])
        core=nopat+sales*(a['da']-a['capex'])-(sales-last)*a['trade_wc']
        funding=p['advance'] if t==1 else (-(p['advance']+p['release'])/4 if 3<=t<=6 else 0)
        fcff=core+funding
        pv=fcff/(1+w)**t
        slope=sales*(1-a['tax'])*min(1,max(0,(t-3)/4))/(1+w)**t
        rows.append(dict(year=2026+t,sales=sales,margin=margin,ebitda=ebitda,nopat=nopat,core=core,funding=funding,fcff=fcff,pv=pv,slope=slope))
    mult=(1+g)*(1-g/a['roic'])/(w-g)/(1+w)**10
    tv=nopat*mult
    value=sum(r['pv'] for r in rows)+tv
    sensitivity=sum(r['slope'] for r in rows)+sales*(1-a['tax'])*mult
    fair=(value+bridge)*1000/shares
    return dict(price=a['price'],shares=shares,bridge=bridge,ev=ev,enterprise=value,fair=fair,gap=fair/a['price']-1,
                implied=p['margin']+(ev-value)/sensitivity,per_point=sensitivity*10/shares,
                tv=tv,tv_share=tv/value,rows=rows)
if __name__=='__main__':
    for case in I['cases']:
        out=estimate(case)
        print(case, {k:round(v,4) for k,v in out.items() if k!='rows'})
        if case=='Base':
            for r in out['rows']:print(*[round(x,4) for x in r.values()])

def duration(years, peak=.25, floor=.18, **kwargs):
    """Years at peak starting in FY33 inclusive, then three equal steps down.
    Post-2036, keep the base sales growth and reinvestment ratio intact.
    Adjust the annuity of peak economics for a finite fade and permanent loss.
    """
    if years<1 or int(years)!=years or peak<floor:raise ValueError('Invalid duration')
    base=estimate(margin=peak,**kwargs)
    w=kwargs.get('wacc',I['cases']['Base']['wacc'])
    g=kwargs.get('g',I['cases']['Base']['g'])
    def drop(t):return (peak-floor)*min(1,max(0,(t-6-years)/3))
    loss=sum(row['sales']*(1-I['tax'])*drop(t)/(1+w)**t for t,row in enumerate(base['rows'],1))
    end=max(10,9+years)
    sales=base['rows'][-1]['sales']
    k=(1-I['tax'])*(1-g/I['roic'])
    for t in range(11,end+1):
        sales*=1+g
        loss+=sales*k*drop(t)/(1+w)**t
    loss+=sales*k*(peak-floor)*(1+g)/(w-g)/(1+w)**end
    return base['fair']-loss*1000/base['shares']

from itertools import product
from dataclasses import dataclass

@dataclass(frozen=True)
class Learner:
    kind: str
    mastery: int
    report: int
    gains: tuple
    willing: bool = True


def allocate(reports, budget, policy):
    if policy not in ('universal','remedial'): raise ValueError('policy')
    if len(reports)!=2 or any(type(x) is not int or not 0<=x<=2 for x in reports) or type(budget) is not int or not 0<=budget<=4: raise ValueError('bounds')
    eligible=[i for i in range(2) if policy=='universal' or reports[i]<2]
    options=[a for a in product(range(5),repeat=2) if sum(a)<=budget and all(a[i]==0 for i in range(2) if i not in eligible)]
    return max(options,key=lambda a:(sum(a),min((a[i] for i in eligible),default=0),-abs(a[0]-a[1]),a))


def audit(policy):
    worst=0; witness=None; count=0
    for t in product(range(3),repeat=2):
        for budget in range(5):
            base=allocate(t,budget,policy)
            for i in range(2):
                for report in range(3):
                    r=list(t); r[i]=report
                    gain=allocate(r,budget,policy)[i]-base[i]
                    count+=1
                    if gain>worst: worst,witness=gain,(t,budget,i,report)
    return worst,witness,count


def teach(learner, sessions, stop=False):
    if learner.kind not in ('human','ai') or type(learner.mastery) is not int or not 0<=learner.mastery<=2 or len(learner.gains)!=2 or any(type(g) is not int or not 0<=g<=2 for g in learner.gains) or type(sessions) is not int or not 0<=sessions<=4 or type(stop) is not bool or type(learner.willing) is not bool: raise ValueError('bounds')
    score=learner.mastery; method=0; history=[]
    for _ in range(sessions if learner.willing and not stop else 0):
        gain=learner.gains[method]
        history.append((method,gain,0))
        score+=gain
        if gain==0: method=1-method
    return score,tuple(history)

if __name__=='__main__':
    print({p:audit(p) for p in ('universal','remedial')})

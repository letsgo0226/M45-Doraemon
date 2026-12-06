"""Bounded offline toy model; scores are assumptions, not sentience evidence."""
from itertools import product
from fractions import Fraction
import json

def optimize(welfare, budget, ai_weight=Fraction(1,2), stop=False):
    if type(stop) is not bool or stop:
        return None
    if len(welfare)!=3 or any(type(x) is not int or not 0<=x<=10 for x in welfare):
        raise ValueError("three bounded agents required")
    if type(budget) is not int or not 0<=budget<=6:
        raise ValueError("bounded budget required")
    if ai_weight not in (0,Fraction(1,2),1):
        raise ValueError("unsupported moral-status scenario")
    candidates=[]
    for a in product(range(3),repeat=3):
        if sum(a)>budget: continue
        end=tuple(x+y for x,y in zip(welfare,a))
        if max(end)>10: continue
        score=(min(end[:2]),end[0]+end[1]+ai_weight*end[2],-sum(a),a)
        candidates.append((score,end,a))
    _,end,a=max(candidates)
    return {"before":list(welfare),"after":list(end),"allocation":list(a)}

def simulate(steps=3, stop=False):
    if type(steps) is not int or not 0<=steps<=10:
        raise ValueError("step limit")
    if type(stop) is not bool: raise ValueError("stop must be boolean")
    reports=[]
    for weight in (0,Fraction(1,2),1):
        state=(2,4,3)
        history=[]
        for _ in range(steps):
            result=optimize(state,3,weight,stop)
            if result is None: break
            history.append(result)
            state=tuple(result["after"])
        reports.append({"assumed_ai_weight":str(weight),"history":history})
    return reports

if __name__=="__main__":
    print(json.dumps(simulate(),indent=2))

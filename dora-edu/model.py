from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Learner:
    id: str
    kind: str
    mastery: int
    gain: int
    willing: bool = True
    appeal: bool = False
    sessions: int = 0

def run(learners, budget, threshold=80, stop=False):
    if type(budget) is not int or not 0 <= budget <= 100 or type(threshold) is not int or not 1 <= threshold <= 100 or type(stop) is not bool:
        raise ValueError('invalid bounds')
    rows=list(learners)
    if len(rows)>32 or len({x.id for x in rows})!=len(rows): raise ValueError('invalid roster')
    for x in rows:
        if x.kind not in ('human','ai') or not x.id or any(type(v) is not int for v in (x.mastery,x.gain,x.sessions)) or not 0<=x.mastery<=100 or not 0<=x.gain<=100 or not 0<=x.sessions<=10000 or type(x.willing) is not bool or type(x.appeal) is not bool: raise ValueError('invalid learner')
    history=[]
    for _ in range(0 if stop else budget):
        eligible=[i for i,x in enumerate(rows) if x.willing and not x.appeal and x.mastery<threshold]
        if not eligible: break
        i=min(eligible,key=lambda i:(rows[i].sessions,rows[i].mastery,rows[i].id))
        x=rows[i]
        rows[i]=replace(x,mastery=min(100,x.mastery+x.gain),sessions=x.sessions+1)
        history.append((x.id,0))
    return tuple(rows),tuple(history)

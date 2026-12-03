import json

def encode(b):
    n=1
    for x in b: n=257*n+x+1
    return n

def decode(n):
    if type(n)!=int or n<1: raise ValueError('code')
    b=[]
    while n>1:
        n,x=divmod(n-1,257); b.append(x)
    if n!=1: raise ValueError('code')
    return bytes(reversed(b))

def checkpoint(state):
    return hex(encode(json.dumps(state,sort_keys=True,separators=(',',':'),allow_nan=False).encode()))

def recover(trusted, damaged, *, stop=False):
    if stop: return {'status':'stopped'}
    state=json.loads(decode(int(trusted,16)))
    if checkpoint(state)!=trusted: raise ValueError('checkpoint')
    return {'status':'recovered','before':damaged,'after':state,'checkpoint':trusted}

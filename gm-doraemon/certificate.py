import json

def verify(trusted, damaged, report):
    raw=json.dumps(report.get('after'),sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    n=1
    for x in raw: n=n*257+x+1
    return report=={'status':'recovered','before':damaged,'after':report.get('after'),'checkpoint':trusted} and hex(n)==trusted

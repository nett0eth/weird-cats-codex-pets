import sys,json
d=open(sys.argv[1],'rb').read(); i=d.index(b'\n'); h=json.loads(d[:i]); p=i+1
for n,l in h: open(sys.argv[2]+'/'+n,'wb').write(d[p:p+l]); p+=l; print(n,l)

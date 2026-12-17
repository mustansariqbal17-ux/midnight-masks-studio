from engine.block import block
from produce import validate
from itertools import product
n=0
for e,side,s,t,u in product(['bonk','escape','catch'],['left','right'],[25,50],[60,80],[98,120]):
    p=block(dict(set='court',item='ball',ending=e,side=side,shirt='red',release=s,bounce=t,finish=u))
    validate(p)
    n+=1
print('Valid boundary combinations',n)

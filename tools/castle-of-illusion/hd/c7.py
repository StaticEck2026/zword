"""Practice: the rooms of world 1 with other plans."""
from base import *
import c1 as O
T={99:54,100:57}
STYLES=[alias(s,7,T) for s in O.STYLES];_n={}
def style(A):
    import copy
    s=copy.copy(O.style(A));s.W=7;s.seed+=5;return s
class _Opt(dict):
    def get(s,A,d=None):return {"map":other(7,A,T)}
OPT=_Opt();dress=O.dress;backs=O.backs;B={}

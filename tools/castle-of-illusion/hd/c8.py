"""Practice: the rooms of world 2 with other plans."""
from base import *
import c2 as O
T={93:69,94:69}
STYLES=[alias(s,8,T) for s in O.STYLES];_n={}
def style(A):
    import copy
    s=copy.copy(O.style(A));s.W=8;s.seed+=5;return s
class _Opt(dict):
    def get(s,A,d=None):return {"map":other(8,A,T)}
OPT=_Opt();dress=O.dress;backs=O.backs;B={}

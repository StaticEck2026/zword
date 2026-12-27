"""Practice: the rooms of world 0 with other plans."""
from base import *
import c0 as O
T={}
STYLES=[alias(s,6,T) for s in O.STYLES];_n={}
def style(A):
    import copy
    s=copy.copy(O.style(A));s.W=6;s.seed+=5;return s
class _Opt(dict):
    def get(s,A,d=None):return {"map":other(6,A,T)}
OPT=_Opt();dress=O.dress;backs=O.backs;B={}

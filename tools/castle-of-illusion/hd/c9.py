"""The rooms of the last fight: Mizrabel's tower."""
from base import *
import c5 as O
T={1:12,2:13,3:14,4:15,5:16,6:17,7:18,8:19,9:20,10:13,11:13,12:11,13:90,14:51,15:26,16:27,17:28,18:29,19:30,20:31,21:32,22:33,23:33,24:35,25:36,26:37,27:38,28:39,29:98,30:78,31:61,32:62,33:63,34:64,42:12,46:88,48:87,49:89,50:20,51:11,0:12,52:12,53:12,67:12}
st=O.mk(0);st.sky={98,99};st.number=0;st.water=set();st.backnight=1
STYLES=[alias(st,9,T)]
def style(A):
    import copy
    s=copy.copy(st);s.W=9;s.seed+=9;return s
class _Opt(dict):
    def get(s,A,d=None):return {"map":other(9,A,T)}
OPT=_Opt();dress=O.dress;B={}
def backs(A):return ("night2",)

"films all clips of the plan, four at a time"
import plan
from concurrent.futures import ProcessPoolExecutor as E
def one(k):plan.S[k][1]();return k
if __name__=="__main__":
    with E(4) as X:print(len(list(X.map(one,range(len(plan.S))))))

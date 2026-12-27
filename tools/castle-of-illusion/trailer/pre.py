import plan;from multiprocessing import Pool
def g(k):plan.S[k][1]();return k
if __name__=="__main__":
    with Pool(4) as p:p.map(g,range(len(plan.S)),1)

import shutil
_c=shutil.copy
shutil.copy=lambda a,b:_c(a.replace("libsms.so","libsmsoc.so"),b)
from jobs import *

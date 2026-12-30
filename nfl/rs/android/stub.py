# stub.py LIBRARY OUTDIR: empty stand-ins for Android's own libraries (libc.so and so on) that name what LIBRARY takes from them,
# so that the linker writes down which library has what. Android brings the real ones.
import sys,subprocess,os,re
names=set(l.strip() for l in open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
M={'acos','asin','atan','atan2','cos','sin','tan','cosh','sinh','tanh','exp','exp2','expm1','log','log10','log2','log1p','pow','fmod','sqrt','cbrt','hypot','floor','ceil','round','trunc','rint','nearbyint','fma','fmax','fmin','ldexp','frexp','lgamma_r','tgamma','roundeven','fdim','copysign','erf','erfc','remainder','sincos','acosh','asinh','atanh'}; M|={m+'f' for m in M}
D={'dlopen','dlsym','dlclose','dlerror','dladdr','dl_iterate_phdr','android_dlopen_ext'}
L={'__android_log_write','__android_log_print'}
g={'c':set(),'m':set(),'dl':set(),'log':set()}
for n in names: g['m' if n in M else 'dl' if n in D else 'log' if n in L else 'c'].add(n)
for k,v in g.items():
    s='#![no_std]\n#![allow(non_snake_case,non_upper_case_globals)]\n#[panic_handler] fn p(_:&core::panic::PanicInfo)->!{loop{}}\n'
    s=s.replace('[no_std]\n','[no_std]\n',1)
    s+=''.join('#[export_name="%s"] pub extern "C" fn x_%s(){}\n'%(n,n) for n in sorted(v))
    open(f'{out}/{k}.rs','w').write(s)
    subprocess.check_call(['rustc','--edition','2021','--target','aarch64-linux-android','--crate-type','cdylib','--crate-name',k+'_','-O','-C','panic=abort','-C','linker=rust-lld','-C','linker-flavor=ld.lld','-C','default-linker-libraries=no','-C',f'link-arg=-soname=lib{k}.so','-o',f'{out}/lib{k}.so',f'{out}/{k}.rs'])
print({k:len(v) for k,v in g.items()})

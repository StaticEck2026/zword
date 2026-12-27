import pefile
p=pefile.PE("exe/PUN.EXE")
for d in p.DIRECTORY_ENTRY_IMPORT:print(d.dll.decode(),[ "%s@%x"%((i.name or b"#%d"%(i.ordinal or 0)).decode(),i.address) for i in d.imports])

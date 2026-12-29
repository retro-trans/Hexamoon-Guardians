"""HEXAMOON.BIN archive reader. Header: 7 category start indices, then (id, sector, size) triples."""
import struct,mmap
class Arc:
    def __init__(s,path):
        s.f=open(path,'rb'); s.b=mmap.mmap(s.f.fileno(),0,access=mmap.ACCESS_READ); s.cat=struct.unpack_from('<7I',s.b,0); s.e=[]
        first=struct.unpack_from('<3I',s.b,28)[1]; o=28
        while o+12<=first*2048:
            i,l,z=struct.unpack_from('<3I',s.b,o)
            if z==0 and l==0: break
            s.e.append((i,l,z)); o+=12
    def get(s,n): i,l,z=s.e[n]; return s.b[l*2048:l*2048+z]

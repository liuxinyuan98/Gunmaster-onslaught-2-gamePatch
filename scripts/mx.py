# -*- coding: utf-8 -*-
import struct

class BR:
    def __init__(self, b, p=0):
        self.b=b; self.bp=p*8
    def ub(self,n):
        v=0
        for _ in range(n):
            v=(v<<1)|((self.b[self.bp>>3]>>(7-(self.bp&7)))&1); self.bp+=1
        return v
    def sb(self,n):
        v=self.ub(n)
        if n and (v>>(n-1))&1: v-=(1<<n)
        return v
    def align(self): self.bp=(self.bp+7)&~7
    def pos(self): return self.bp//8

def read_matrix(b,p):
    r=BR(b,p)
    sx=sy=1.0; r0=r1=0.0; tx=ty=0.0
    if r.ub(1):
        n=r.ub(5); sx=r.sb(n)/65536.0; sy=r.sb(n)/65536.0
    if r.ub(1):
        n=r.ub(5); r0=r.sb(n)/65536.0; r1=r.sb(n)/65536.0
    n=r.ub(5); tx=r.sb(n); ty=r.sb(n)
    r.align()
    return {'sx':sx,'sy':sy,'r0':r0,'r1':r1,'tx':tx,'ty':ty}, r.pos()

def skip_cx(b,p):
    r=BR(b,p)
    ha=r.ub(1); hm=r.ub(1); n=r.ub(4)
    if hm: r.ub(4*n)
    if ha: r.ub(4*n)
    r.align(); return r.pos()

def parse_po2(b):
    flags=b[0]; p=1
    depth=struct.unpack_from('<H',b,p)[0]; p+=2
    out={'flags':flags,'depth':depth,'cid':None,'name':None,'mx':None,'ratio':None}
    if flags&2: out['cid']=struct.unpack_from('<H',b,p)[0]; p+=2
    if flags&4:
        out['mx'],p=read_matrix(b,p)
    if flags&8: p=skip_cx(b,p)
    if flags&0x10:
        out['ratio']=struct.unpack_from('<H',b,p)[0]; p+=2
    if flags&0x20:
        e=b.index(b'\0',p); out['name']=b[p:e].decode('utf-8','replace'); p=e+1
    if flags&0x40:
        out['clipdepth']=struct.unpack_from('<H',b,p)[0]; p+=2
    return out

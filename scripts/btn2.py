# -*- coding: utf-8 -*-
"""Parse DefineButton2 (tag 34) per Ruffle semantics."""
import struct

class BR:
    def __init__(self, b, p=0):
        self.b=b; self.bp=p*8; self.p=p
    def ub(self, n):
        v=0
        for _ in range(n):
            v=(v<<1)|((self.b[self.bp>>3]>>(7-(self.bp&7)))&1); self.bp+=1
        return v
    def sb(self, n):
        v=self.ub(n)
        if n and (v>>(n-1))&1: v-= (1<<n)
        return v
    def align(self):
        self.bp=(self.bp+7)&~7
    def pos(self):
        return (self.bp+7)//8

def skip_matrix(d, p):
    r=BR(d,p)
    if r.ub(1):
        n=r.ub(5); r.sb(n); r.sb(n)
    if r.ub(1):
        n=r.ub(5); r.sb(n); r.sb(n)
    n=r.ub(5); r.sb(n); r.sb(n)
    r.align(); return r.pos()

def skip_cx(d, p):
    r=BR(d,p)
    has_add=r.ub(1); has_mult=r.ub(1); n=r.ub(4)
    if has_mult: r.ub(4*n)
    if has_add: r.ub(4*n)
    r.align(); return r.pos()

def parse(data):
    cid=struct.unpack_from('<H',data,0)[0]
    ver_flags=data[2]; actoff=struct.unpack_from('<H',data,3)[0]
    p=5; recs=[]
    while True:
        fl=data[p]; p+=1
        if fl==0: break
        rid,dep=struct.unpack_from('<HH',data,p); p+=4
        p=skip_matrix(data,p); p=skip_cx(data,p)
        if fl&0x10:
            nf=data[p]; p+=1
            raise NotImplementedError('filters')
        if fl&0x20:
            p+=1
        recs.append((fl,rid,dep))
    # Ruffle reads actions right after records
    acts=[]
    while p < len(data):
        start=p
        ln,fl=struct.unpack_from('<HH',data,p); p+=4
        if ln==0:
            body=data[p:]
            acts.append({'start':start,'len':0,'cond':fl,'hdr_len':4,'body_off':p,'body':body})
            p=len(data); break
        body=data[p:p+ln-4]; p+=ln-4
        acts.append({'start':start,'len':ln,'cond':fl,'hdr_len':4,'body_off':p-(ln-4),'body':body})
        if ln==0: break
    return {'cid':cid,'flags':ver_flags,'actoff':actoff,'recs':recs,'acts':acts,'end':p}

if __name__=='__main__':
    import sys
    from swflib import Swf
    swf=Swf(open(sys.argv[1] if len(sys.argv)>1 else 'gmo2.swf','rb').read())
    for a in sys.argv[2:]:
        idx=int(a); r=parse(swf.tags[idx]['data'])
        print('=== idx',idx,'cid',r['cid'],'actoff',r['actoff'],'recs',r['recs'],'end',r['end'],'datalen',len(swf.tags[idx]['data']))
        for k,ac in enumerate(r['acts']):
            print('  act',k,'start',ac['start'],'hdr_len',ac['len'],'cond',hex(ac['cond']),'bodylen',len(ac['body']),'body_off',ac['body_off'])
            print('    head',ac['body'][:24].hex())

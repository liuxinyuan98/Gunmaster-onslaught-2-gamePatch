# -*- coding: utf-8 -*-
"""解析 PlaceObject2(26) 的 ClipActions（按 Ruffle 语义）"""
import struct, sys
sys.path.insert(0,'.')
import swflib

def bits_read(buf, bitpos, n):
    v=0
    for _ in range(n):
        v=(v<<1)|((buf[bitpos>>3]>>(7-(bitpos&7)))&1); bitpos+=1
    return v, bitpos

def skip_matrix(buf, p):
    bp=p*8
    has_s,_=bits_read(buf,bp,1); bp+=1
    if has_s:
        n,_=bits_read(buf,bp,5); bp+=5
        bp+=2*n
    has_r,_=bits_read(buf,bp,1); bp+=1
    if has_r:
        n,_=bits_read(buf,bp,5); bp+=5
        bp+=2*n
    n,_=bits_read(buf,bp,5); bp+=5
    bp+=2*n
    bp=(bp+7)&~7
    return bp>>3

def skip_cxform(buf, p, with_alpha):
    bp=p*8
    has_add,_=bits_read(buf,bp,1); bp+=1
    has_mult,_=bits_read(buf,bp,1); bp+=1
    n,_=bits_read(buf,bp,4); bp+=4
    cnt=4 if with_alpha else 3
    if has_mult: bp+=cnt*n
    if has_add: bp+=cnt*n
    bp=(bp+7)&~7
    return bp>>3

def parse_po2(data, swf_ver=6):
    flags=data[0]; p=1
    depth=struct.unpack_from('<H',data,p)[0]; p+=2
    out={'flags':flags,'depth':depth}
    if flags&0x02:
        out['cid']=struct.unpack_from('<H',data,p)[0]; p+=2
    if flags&0x04:
        p=skip_matrix(data,p)
    if flags&0x08:
        p=skip_cxform(data,p,True)
    if flags&0x10:
        p+=2
    if flags&0x20:
        e=data.index(b'\0',p); out['name']=data[p:e].decode('utf-8','replace'); p=e+1
    if flags&0x40:
        out['clipdepth']=struct.unpack_from('<H',data,p)[0]; p+=2
    if flags&0x80:
        # clip actions: reserved u16, allEventFlags u32 (SWF>=6) then records
        q=p
        res=struct.unpack_from('<H',data,q)[0]; q+=2
        allf=struct.unpack_from('<I',data,q)[0]; q+=4
        acts=[]
        while True:
            ev=struct.unpack_from('<I',data,q)[0]; q+=4
            if ev==0: break
            ln=struct.unpack_from('<I',data,q)[0]; q+=4
            kc=None
            if ev & 0x020000:  # keypress
                kc=data[q]; q+=1
            a=data[q:q+ln]; q+=ln
            acts.append((ev,kc,a))
        out['clipactions']=acts
        p=q
    out['end']=p
    return out

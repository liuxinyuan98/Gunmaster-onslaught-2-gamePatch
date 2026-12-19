# -*- coding: utf-8 -*-
"""遍历 sprite(39) 内部子 tag 的 DoAction 常量池与字符串。"""
import struct, sys
from swflib import Swf

def subtags(data):
    # sprite: id u16, framecount u16, then tags until end
    p=4; out=[]
    while p < len(data):
        hdr=struct.unpack_from('<H',data,p)[0]; code=hdr>>6; ln=hdr&0x3f; hl=2
        if ln==0x3f:
            ln=struct.unpack_from('<I',data,p+2)[0]; hl=6
        out.append((code, data[p+hl:p+hl+ln]))
        p+=hl+ln
        if code==0: break
    return out

def pool_of(body):
    cnt=struct.unpack_from('<H',body,0)[0]; i=2; out=[]
    for _ in range(cnt):
        e=body.index(b'\0',i); out.append(body[i:e]); i=e+1
    return out, i

if __name__=='__main__':
    sw=Swf(open('gmo2.swf','rb').read())
    for a in sys.argv[1:]:
        idx=int(a); t=sw.tags[idx]
        print('==== tag idx',idx,'code',t['code'],'len',t['len'])
        for k,(code,body) in enumerate(subtags(t['data'])):
            if code==12:
                try:
                    pool,pend=pool_of(body)
                except Exception as e:
                    print('  sub',k,'DoAction no pool',body[:20].hex()); continue
                print('  sub',k,'DoAction len',len(body),'pool',[s.decode('utf-8','replace') for s in pool])
                print('   code',body[pend:].hex())

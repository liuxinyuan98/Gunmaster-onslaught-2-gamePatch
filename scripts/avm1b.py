# -*- coding: utf-8 -*-
"""AVM1 反汇编器 v4：内联处理 ConstantPool，正确解析 Push/DefineFunction/分支。"""
import struct

OPS = {
    0x00:'End',0x04:'NextFrame',0x05:'PreviousFrame',0x06:'Play',0x07:'Stop',0x08:'ToggleQuality',
    0x09:'StopSounds',0x0A:'Add',0x0B:'Subtract',0x0C:'Multiply',0x0D:'Divide',0x0E:'Equals',0x0F:'Less',
    0x10:'And',0x11:'Or',0x12:'Not',0x13:'StringEquals',0x14:'StringLength',0x15:'StringExtract',
    0x17:'Pop',0x18:'ToInteger',0x1C:'GetVariable',0x1D:'SetVariable',0x20:'SetTarget2',0x21:'StringAdd',
    0x22:'GetProperty',0x23:'SetProperty',0x24:'CloneSprite',0x25:'RemoveSprite',0x26:'Trace',
    0x27:'StartDrag',0x28:'EndDrag',0x29:'StringLess',0x2A:'Throw',0x2B:'CastOp',0x2C:'ImplementsOp',
    0x30:'RandomNumber',0x31:'MBStringLength',0x32:'CharToAscii',0x33:'AsciiToChar',0x34:'GetTime',
    0x35:'MBStringExtract',0x36:'MBCharToAscii',0x37:'MBAsciiToChar',0x3A:'Delete',0x3B:'Delete2',
    0x3C:'DefineLocal',0x3D:'CallFunction',0x3E:'Return',0x3F:'Modulo',0x40:'NewObject',0x41:'DefineLocal2',
    0x42:'InitArray',0x43:'InitObject',0x44:'TypeOf',0x45:'TargetPath',0x46:'Enumerate',0x47:'Add2',
    0x48:'Less2',0x49:'Equals2',0x4A:'ToNumber',0x4B:'ToString',0x4C:'PushDuplicate',0x4D:'StackSwap',
    0x4E:'GetMember',0x4F:'SetMember',0x50:'Increment',0x51:'Decrement',0x52:'CallMethod',0x53:'NewMethod',
    0x54:'InstanceOf',0x55:'Enumerate2',0x60:'BitAnd',0x61:'BitOr',0x62:'BitXor',0x63:'BitLShift',
    0x64:'BitRShift',0x65:'BitURShift',0x66:'StrictEquals',0x67:'Greater',0x68:'StringGreater',0x69:'Extends',
    0x81:'GotoFrame',0x83:'GetUrl',0x87:'StoreRegister',0x88:'ConstantPool',0x8A:'WaitForFrame',
    0x8B:'SetTarget',0x8C:'GotoLabel',0x8D:'WaitForFrame2',0x8E:'DefineFunction2',0x8F:'Try',
    0x94:'With',0x96:'Push',0x99:'Jump',0x9A:'GetUrl2',0x9B:'DefineFunction',0x9D:'If',0x9E:'Call',
    0x9F:'GotoFrame2',
}

def parse_pool(body):
    cnt=struct.unpack_from('<H',body,0)[0]
    i=2; out=[]
    for _ in range(cnt):
        e=body.index(b'\0',i)
        out.append(body[i:e].decode('utf-8','replace'))
        i=e+1
    return out

def disasm(d, consts=None, base=0, indent=0):
    out=[]; i=0; pad='  '*indent; n=len(d)
    consts=list(consts) if consts else []
    while i < n:
        st=i; op=d[i]; i+=1
        if op>=0x80:
            if i+2>n: break
            ln=struct.unpack_from('<H',d,i)[0]; i+=2
            body=d[i:i+ln]
        else:
            ln=0; body=b''
        name=OPS.get(op,'Unknown_%02X'%op)
        extra=''
        if name=='ConstantPool':
            consts=parse_pool(body)
            extra=' (%d consts)'%len(consts)
        elif name=='Push':
            j=0; vals=[]
            while j<len(body):
                t=body[j]; j+=1
                if t==0:
                    e=body.index(b'\0',j); vals.append('"%s"'%body[j:e].decode('utf-8','replace')); j=e+1
                elif t==1: vals.append('f32(%g)'%struct.unpack_from('<f',body,j)[0]); j+=4
                elif t==2: vals.append('null')
                elif t==3: vals.append('undef')
                elif t==4: vals.append('reg%d'%body[j]); j+=1
                elif t==5: vals.append('bool%d'%body[j]); j+=1
                elif t==6: vals.append('f64(%g)'%struct.unpack_from('<d',body,j)[0]); j+=8
                elif t==7: vals.append('int(%d)'%struct.unpack_from('<i',body,j)[0]); j+=4
                elif t==8:
                    k=body[j]; j+=1; vals.append('"%s"'%(consts[k] if k<len(consts) else 'c%d'%k))
                elif t==9:
                    k=struct.unpack_from('<H',body,j)[0]; j+=2; vals.append('"%s"'%(consts[k] if k<len(consts) else 'c16#%d'%k))
                else: vals.append('?%d'%t); break
            extra=' '+', '.join(vals)
        elif name in ('Jump','If'):
            off=struct.unpack_from('<h',body,0)[0]
            extra=' -> %05d'%(base+i+ln+off)
        elif name in ('DefineFunction','DefineFunction2'):
            j=0
            e=body.index(b'\0',j); fname=body[j:e].decode('utf-8','replace'); j=e+1
            np=struct.unpack_from('<H',body,j)[0]; j+=2
            if op==0x8E:
                regs=body[j]; j+=1
                flags=struct.unpack_from('<H',body,j)[0]; j+=2
                plist=[]
                for _ in range(np):
                    e=body.index(b'\0',j); plist.append(body[j:e].decode('utf-8','replace')); j=e+1+1
                extra=' %s(%s) regs=%d'%(fname,', '.join(plist),regs)
            else:
                plist=[]
                for _ in range(np):
                    e=body.index(b'\0',j); plist.append(body[j:e].decode('utf-8','replace')); j=e+1
                extra=' %s(%s)'%(fname,', '.join(plist))
            clen=struct.unpack_from('<H',body,j)[0]; j+=2
            extra+=' [code %d]'%clen
            out.append('%s%05d %-15s%s'%(pad,base+st,name,extra))
            if j+clen<=len(body):
                out.extend(disasm(body[j:j+clen],consts,0,indent+2))
            i=st+1+2+ln
            continue
        elif name=='With':
            wlen=struct.unpack_from('<H',body,0)[0]
            out.append('%s%05d %-15s wlen=%d'%(pad,base+st,name,wlen))
            out.extend(disasm(body[2:2+wlen],consts,0,indent+1))
            i=st+1+2+ln
            continue
        elif name=='StoreRegister': extra=' reg%d'%body[0]
        elif name=='GotoFrame': extra=' frame=%d'%struct.unpack_from('<H',body,0)[0]
        elif name=='SetTarget': extra=' "%s"'%body.rstrip(b'\0').decode('utf-8','replace')
        elif name=='GotoLabel': extra=' "%s"'%body.rstrip(b'\0').decode('utf-8','replace')
        elif name=='WaitForFrame': extra=' frame=%d skip=%d'%(struct.unpack_from('<H',body,0)[0], body[2])
        out.append('%s%05d %-15s%s'%(pad,base+st,name,extra))
        i=st+1+(2+ln if op>=0x80 else 0)
    return out

def dis_script(d):
    """d: 完整 action 块（可含前导 ConstantPool）"""
    consts=[]
    if d[:1]==b'\x88':
        ln=struct.unpack_from('<H',d,1)[0]
        consts=parse_pool(d[3:3+ln])
    return disasm(d,consts,0,0)

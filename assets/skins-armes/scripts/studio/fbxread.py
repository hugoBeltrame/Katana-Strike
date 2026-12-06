import struct, zlib, sys, json
def read(path):
    data=open(path,'rb').read()
    ver=struct.unpack_from('<I',data,23)[0]
    big=ver>=7500
    def node(o):
        if big:
            end,nprop,plen=struct.unpack_from('<QQQ',data,o); o+=24
        else:
            end,nprop,plen=struct.unpack_from('<III',data,o); o+=12
        nl=data[o]; o+=1
        if end==0: return None,o
        name=data[o:o+nl].decode('latin1'); o+=nl
        props=[]
        for _ in range(nprop):
            t=chr(data[o]); o+=1
            if t=='Y': props.append(struct.unpack_from('<h',data,o)[0]); o+=2
            elif t=='C': props.append(bool(data[o])); o+=1
            elif t=='I': props.append(struct.unpack_from('<i',data,o)[0]); o+=4
            elif t=='F': props.append(struct.unpack_from('<f',data,o)[0]); o+=4
            elif t=='D': props.append(struct.unpack_from('<d',data,o)[0]); o+=8
            elif t=='L': props.append(struct.unpack_from('<q',data,o)[0]); o+=8
            elif t in 'fdlib':
                n,enc,cl=struct.unpack_from('<III',data,o); o+=12
                raw=data[o:o+cl]; o+=cl
                if enc==1: raw=zlib.decompress(raw)
                fmt={'f':'f','d':'d','l':'q','i':'i','b':'?'}[t]
                props.append(list(struct.unpack('<%d%s'%(n,fmt),raw)))
            elif t in 'SR':
                n=struct.unpack_from('<I',data,o)[0]; o+=4
                b=data[o:o+n]; o+=n
                props.append(b.decode('latin1') if t=='S' else b)
        children=[]
        while o<end:
            c,o2=node(o)
            if c is None: o=o2; break
            children.append(c); o=o2
        o=end
        return {'n':name,'p':props,'c':children},o
    o=27; top=[]
    while o<len(data)-160:
        nd,o=node(o)
        if nd is None: break
        top.append(nd)
    return top
def find(nodes,name): return [n for n in nodes if n['n']==name]
def props70(n):
    out={}
    for c in n['c']:
        if c['n']=='Properties70':
            for p in c['c']:
                out[p['p'][0]]=p['p'][4:]
    return out
def parse(path):
    top=read(path)
    objs=find(top,'Objects')[0]['c']
    conns=[c['p'] for c in find(top,'Connections')[0]['c']]
    models={}; cnodes={}; curves={}
    for ob in objs:
        if ob['n']=='Model':
            models[ob['p'][0]]={'name':ob['p'][1].split('\x00')[0],'type':ob['p'][2],'props':props70(ob)}
        elif ob['n']=='AnimationCurveNode':
            cnodes[ob['p'][0]]={'name':ob['p'][1].split('\x00')[0],'props':props70(ob),'curves':{}}
        elif ob['n']=='AnimationCurve':
            d={c['n']:c['p'][0] for c in ob['c'] if c['p']}
            curves[ob['p'][0]]={'t':d.get('KeyTime'),'v':d.get('KeyValueFloat')}
    parent={}
    for c in conns:
        kind,ch,par=c[0],c[1],c[2]
        if ch in curves and par in cnodes: cnodes[par]['curves'][c[3]]=curves[ch]
        elif ch in cnodes and par in models: cnodes[ch]['model']=par
        elif ch in models and (par in models or par==0): parent[ch]=par
    return models,cnodes,parent
if __name__=='__main__':
    m,cn,par=parse(sys.argv[1])
    for k,v in m.items():
        print(v['name'],v['type'],'parent',m.get(par.get(k),{}).get('name'),{kk:vv for kk,vv in v['props'].items() if kk in('Lcl Translation','Lcl Rotation','PreRotation','PostRotation','RotationOrder','Lcl Scaling')})
    for k,v in cn.items():
        if 'model' in v:
            print(' CN',m[v['model']]['name'],v['name'],{a:(len(c['t']), c['v'][:3]) for a,c in v['curves'].items()})

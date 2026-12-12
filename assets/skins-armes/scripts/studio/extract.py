import json, glob, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from fbxread import parse
base=sys.argv[1]; meta=json.load(open(os.path.join(base,'skins_meta.json')))
TICK=46186158000
out={}
for s in meta:
    item=s['ItemId']; out[item]={}
    for anim,info in s['Animations'].items():
        m,cn,par=parse(os.path.join(base,info['Fbx']))
        bones={}
        for k,v in m.items():
            if v['type']!='LimbNode': continue
            p=m.get(par.get(k),{})
            bones[k]={'name':v['name'],'parent':p.get('name') if p.get('type')=='LimbNode' else None,
                      'restT':v['props'].get('Lcl Translation',[0,0,0]),'restR':v['props'].get('Lcl Rotation',[0,0,0])}
        # rest from the model file instead (anim file Lcl = frame 0 of evaluation)
        mm,_,_=parse(os.path.join(base,os.path.dirname(info['Fbx']),item+'.fbx'))
        rest={v['name']:(v['props'].get('Lcl Translation',[0,0,0]),v['props'].get('Lcl Rotation',[0,0,0])) for v in mm.values() if v['type']=='LimbNode'}
        tracks={}; times=None
        for c in cn.values():
            if 'model' not in c or c['model'] not in bones or c['name'] not in ('T','R'): continue
            b=bones[c['model']]; tr=tracks.setdefault(b['name'],{'parent':b['parent'],'restT':rest[b['name']][0],'restR':rest[b['name']][1]})
            ch=[c['curves'].get('d|'+a) for a in 'XYZ']
            n=max(len(x['t']) for x in ch if x)
            tt=[x for x in ch if x and len(x['t'])==n][0]['t']
            if times is None or len(tt)>len(times): times=tt
            vals=[]
            for i in range(n):
                vals.append([ (x['v'][i] if x and len(x['v'])==n else (x['v'][0] if x else c['props'].get('d|'+'XYZ'[j],[0])[0])) for j,x in enumerate(ch)])
            tr[c['name']]=vals
        out[item][anim]={'fps':info['fps'],'loop':info['loop'],'times':[round((t-times[0])/TICK,4) for t in times],'bones':tracks}
json.dump(out,open(sys.argv[2],'w'))
for item,a in out.items():
    print(item,{k:(len(v['times']),v['times'][-1],list(v['bones'])) for k,v in a.items()})

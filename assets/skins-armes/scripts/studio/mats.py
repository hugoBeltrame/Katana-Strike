import sys,os,json,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fbxread import read,find,props70
base=sys.argv[1]; meta=json.load(open(os.path.join(base,'skins_meta.json')))
out={}
for s in meta:
    item=s['ItemId']; f=os.path.join(base,os.path.dirname(s['Animations']['Idle']['Fbx']),item+'.fbx')
    top=read(f); objs=find(top,'Objects')[0]['c']; conns=[c['p'] for c in find(top,'Connections')[0]['c']]
    models={o['p'][0]:o['p'][1].split('\x00')[0] for o in objs if o['n']=='Model'}
    mats={}
    for o in objs:
        if o['n']=='Material':
            p=props70(o); mats[o['p'][0]]={'name':o['p'][1].split('\x00')[0],'diffuse':p.get('DiffuseColor'),'emissive':p.get('EmissiveColor'),'emisF':p.get('EmissiveFactor'),'opacity':p.get('Opacity') or p.get('TransparencyFactor'),'shin':p.get('Shininess'),'refl':p.get('ReflectionFactor')}
    m2={}
    for c in conns:
        if c[1] in mats and c[2] in models: m2.setdefault(models[c[2]],[]).append(mats[c[1]]['name'])
    out[item]={'mats':{v['name']:v for v in mats.values()},'mesh':m2}
json.dump(out,open('mats.json','w'),indent=0)
for k,v in list(out.items())[:2]:
    print(k); [print('  ',n,m) for n,m in v['mats'].items()]; print('  ',v['mesh'])
import collections
allm=collections.Counter(n for v in out.values() for n in v['mats'])
print(sorted(allm))
print('multi-mat meshes',[(k,m) for k,v in out.items() for m,l in v['mesh'].items() if len(l)>1][:10])

"""COS-004 · anims.json (extract.py) -> un JSON par skin : poses par os, relatives à la pose de repos.
Usage : python3 anim_json.py anims.json OUT_DIR
Format : {Anim: {loop, t: [s], parent: {os: parent|null}, k: {os: [px,py,pz,qx,qy,qz,qw] * images}}}
Repère FBX de l'os (unités Blender). Côté Studio (constaté à l'import) : position (-x, y, -z) * 100,
quaternion (-qx, qy, -qz, qw) -> Pose.CFrame (voir README, section Import Studio)."""
import json, math, os, sys
def rx(a): c,s=math.cos(a),math.sin(a); return [[1,0,0],[0,c,-s],[0,s,c]]
def ry(a): c,s=math.cos(a),math.sin(a); return [[c,0,s],[0,1,0],[-s,0,c]]
def rz(a): c,s=math.cos(a),math.sin(a); return [[c,-s,0],[s,c,0],[0,0,1]]
def mm(a,b): return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def tp(a): return [[a[j][i] for j in range(3)] for i in range(3)]
def mv(a,v): return [sum(a[i][k]*v[k] for k in range(3)) for i in range(3)]
def euler(r): r=[math.radians(x) for x in r]; return mm(rz(r[2]),mm(ry(r[1]),rx(r[0])))  # ordre FBX XYZ
def quat(m):
    t=m[0][0]+m[1][1]+m[2][2]
    if t>0:
        s=math.sqrt(t+1)*2; w=s/4; x=(m[2][1]-m[1][2])/s; y=(m[0][2]-m[2][0])/s; z=(m[1][0]-m[0][1])/s
    elif m[0][0]>m[1][1] and m[0][0]>m[2][2]:
        s=math.sqrt(1+m[0][0]-m[1][1]-m[2][2])*2; w=(m[2][1]-m[1][2])/s; x=s/4; y=(m[0][1]+m[1][0])/s; z=(m[0][2]+m[2][0])/s
    elif m[1][1]>m[2][2]:
        s=math.sqrt(1+m[1][1]-m[0][0]-m[2][2])*2; w=(m[0][2]-m[2][0])/s; x=(m[0][1]+m[1][0])/s; y=s/4; z=(m[1][2]+m[2][1])/s
    else:
        s=math.sqrt(1+m[2][2]-m[0][0]-m[1][1])*2; w=(m[1][0]-m[0][1])/s; x=(m[0][2]+m[2][0])/s; y=(m[1][2]+m[2][1])/s; z=s/4
    if w<0: w,x,y,z=-w,-x,-y,-z
    return [x,y,z,w]
src=json.load(open(sys.argv[1])); od=sys.argv[2]; os.makedirs(od,exist_ok=True)
for item,anims in src.items():
    js={}
    for anim,a in anims.items():
        k={}
        for n,b in a['bones'].items():
            RrT=tp(euler(b['restR'])); Tr=b['restT']; N=len(a['times'])
            T=b.get('T',[Tr]*N); R=b.get('R',[b['restR']]*N); rows=[]
            for i in range(N):
                rows+=[round(x,4) for x in mv(RrT,[T[i][j]-Tr[j] for j in range(3)])+quat(mm(RrT,euler(R[i])))]
            k[n]=rows
        js[anim]={'loop':a['loop'],'t':a['times'],'parent':{n:b['parent'] for n,b in a['bones'].items()},'k':k}
    json.dump(js,open(os.path.join(od,item+'.json'),'w'),separators=(',',':'))

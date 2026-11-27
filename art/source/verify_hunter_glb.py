from pathlib import Path
import json,math,struct,numpy as np
root=Path('.');p=(root/'assets/models/hunter.glb').read_bytes();magic,version,size=struct.unpack_from('<III',p);n,_=struct.unpack_from('<II',p,12);d=json.loads(p[20:20+n]);b=p[28+n:]
manifest=json.loads((root/'assets/models/manifest.json').read_text());hunter=next(s for s in manifest['assets'] if s['asset']=='hunter');assert size==len(p)==hunter['bytes']==804556 and hunter['animation_fps']==120
assert manifest['total_bytes']==sum((root/s['path'].removeprefix('res://')).stat().st_size for s in manifest['assets'])==1990612
nodes=d['nodes'];names={q['name']:i for i,q in enumerate(nodes)};parents={c:i for i,n in enumerate(nodes) for c in n.get('children',[])};animations={a['name']:a for a in d['animations']}
def acc(i):
 a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]);w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride',dt.itemsize*w)
 return np.ndarray((a['count'],w),dtype=dt,buffer=b,offset=o,strides=(s,dt.itemsize)).astype(float)
def rot(q):
 q=np.array(q,dtype=float);q/=np.linalg.norm(q);x,y,z,w=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def slerp(a,b,t):
 a=np.array(a);a/=np.linalg.norm(a);b=np.array(b);b/=np.linalg.norm(b);c=float(a@b)
 if c<0:b=-b;c=-c
 if c>.9995:
  q=a+t*(b-a);return q/np.linalg.norm(q)
 th=math.acos(np.clip(c,-1,1));return (math.sin((1-t)*th)*a+math.sin(t*th)*b)/math.sin(th)
assert set(animations)=={'idle','draw','release'}
channels={}
for name,length in [('idle',2),('draw',1),('release',.4)]:
 a=animations[name];assert abs(max(acc(s['input'])[-1,0] for s in a['samplers'])-length)<1e-6
 channels[name]=[]
 for c in a['channels']:
  s=a['samplers'][c['sampler']];ts=acc(s['input'])[:,0];vs=acc(s['output']);assert np.all(np.diff(ts)>0) and ts[0]==0 and s.get('interpolation','LINEAR')=='LINEAR';channels[name].append((c['target']['node'],c['target']['path'],ts,vs))
def matrices(action=None,t=0):
 values=[{'translation':n.get('translation',[0,0,0]),'rotation':n.get('rotation',[0,0,0,1]),'scale':n.get('scale',[1,1,1])} for n in nodes]
 if action:
  for target,path,ts,vs in channels[action]:
   j=max(0,min(len(ts)-2,int(np.searchsorted(ts,t,side='right')-1)));f=float(np.clip((t-ts[j])/(ts[j+1]-ts[j]),0,1));values[target][path]=slerp(vs[j],vs[j+1],f) if path=='rotation' else vs[j]+f*(vs[j+1]-vs[j])
 result={}
 def world(i):
  if i in result:return result[i]
  v=values[i];m=np.eye(4);m[:3,:3]=rot(v['rotation'])@np.diag(v['scale']);m[:3,3]=v['translation']
  if i in parents:m=world(parents[i])@m
  result[i]=m;return m
 for i in range(len(nodes)):world(i)
 return result
rest=matrices()
def pts(name,mat=None):
 m=d['meshes'][nodes[names[name]]['mesh']];p=np.concatenate([acc(q['attributes']['POSITION']) for q in m['primitives'] if mat is None or d['materials'][q['material']]['name'].endswith(mat)])
 return np.unique(p,axis=0)
def transform(m,p):return (m[:3,:3]@np.array(p).T).T+m[:3,3]
leather=pts('DrawHandGeometry','ToonLeather');pouch_local=(leather.min(0)+leather.max(0))*.5;ends={};forks={}
for name in ('ElasticLeft','ElasticRight'):
 q=pts(name+'Geometry');a=q[q[:,1]<1e-5].mean(0);z=q[q[:,1]>.99999].mean(0);ends[name]=(a,z)
 forks[name]=transform(np.linalg.inv(rest[names['RightArm']]),transform(rest[names[name+'Geometry']],a))
farm=pts('LeftForearmGeometry');dire=rest[names['DrawHand']][:3,3]-rest[names['LeftForearm']][:3,3];dire/=np.linalg.norm(dire);pr=farm@dire;arm_ends=(farm[np.abs(pr-pr.min())<1e-5].mean(0),farm[np.abs(pr-pr.max())<1e-5].mean(0));reports=[]
for frequency in (60,120,240):
 for action,length in [('idle',2),('draw',1),('release',.4)]:
  gaps=[];arm_gaps=[];arm_lengths=[];worst={'gap_m':0};runtime_draw_max=0
  for t in np.arange(round(length*frequency)+1)/frequency:
   mats=matrices(action,float(t));pouch=transform(mats[names['DrawHandGeometry']],pouch_local)
   for name,(a,z) in ends.items():
    a=transform(mats[names[name+'Geometry']],a);z=transform(mats[names[name+'Geometry']],z);fork=transform(mats[names['RightArm']],forks[name]);gap=float(np.linalg.norm(z-pouch));gaps.append((np.linalg.norm(a-fork),gap))
    if gap>worst['gap_m']:worst={'band':name,'time_s':float(t),'gap_m':gap,'design_px':gap*50}
    if action=='draw' and t>=.25:runtime_draw_max=max(runtime_draw_max,gap)
   e,h=transform(mats[names['LeftForearmGeometry']],arm_ends);sh=mats[names['LeftArm']][:3,3];arm_gaps.append((np.linalg.norm(e-mats[names['LeftForearm']][:3,3]),np.linalg.norm(h-mats[names['DrawHand']][:3,3])));arm_lengths.append((np.linalg.norm(e-sh),np.linalg.norm(h-e)))
  gaps=np.array(gaps);arm_gaps=np.array(arm_gaps);arm_lengths=np.array(arm_lengths)
  reports.append({'action':action,'sample_hz':frequency,'max_fork_gap_m':float(gaps[:,0].max()),'pouch_worst':worst,'runtime_draw_pouch_gap_px':runtime_draw_max*50 if action=='draw' else None,'max_arm_joint_gap_m':float(arm_gaps.max()),'upper_length_range_m':[float(arm_lengths[:,0].min()),float(arm_lengths[:,0].max())],'forearm_length_range_m':[float(arm_lengths[:,1].min()),float(arm_lengths[:,1].max())]})
print(json.dumps({'hunter_bytes':len(p),'total_character_bytes':manifest['total_bytes'],'animation_fps':hunter['animation_fps'],'hunter_glb_geometry':reports},indent=2))

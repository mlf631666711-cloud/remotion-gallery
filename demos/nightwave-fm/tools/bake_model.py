"""Produce portable indexed meshes, with per-part pivots authored by the viewer.
Usage: python bake_model.py <project> <optional Blender arrays.npz>
The original code and inputs must be trusted. Run in a working copy.
"""
import sys,os,json,re,subprocess as sp
from pathlib import Path
import numpy as np
import struct,io,tempfile
R=Path(sys.argv[1]).resolve()
project=json.loads((R/'project.json').read_text('utf8'))
id=project['id']
O=R/'original'
class GLB:
 def __init__(self):
  self.doc={'asset':{'version':'2.0','generator':'Motion Archive / '+id},'buffers':[{}],'bufferViews':[],'accessors':[],'nodes':[],'meshes':[],'scene':0,'scenes':[{'nodes':[]}],'materials':[]}
  self.buf=bytearray()
 def bytes(self,data):
  while len(self.buf)%4:self.buf.append(0)
  self.doc['bufferViews'].append(dict(buffer=0,byteOffset=len(self.buf),byteLength=len(data)))
  self.buf.extend(data);return len(self.doc['bufferViews'])-1
 def accessor(self,a,typ,number,limits=False):
  d=dict(bufferView=self.bytes(a.tobytes()),type=typ,count=len(a),componentType=number)
  self.doc['bufferViews'][-1]['target']=34963 if typ=='SCALAR' else 34962
  if limits:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  self.doc['accessors'].append(d)
  return len(self.doc['accessors'])-1
 def tex(self,raw,fmt='image/png'):
  i=len(self.doc.setdefault('images',[]))
  self.doc['images'].append(dict(bufferView=self.bytes(raw),mimeType=fmt))
  self.doc.setdefault('textures',[]).append(dict(source=i))
  return i
 def obj(self,name,v,f,hexcolor,rough=.44,metal=.16,alpha=1,uv=None,tex=None,emissive=0,mask=False):
  v=np.array(v,'f4');f=np.asarray(f).reshape(-1,3).astype('i4')
  a,b,c=v[f[:,0],:3],v[f[:,1],:3],v[f[:,2],:3]
  nn=np.cross(b-a,c-a)
  valid=(nn**2).sum(1)>1e-32
  if not valid.any():return
  # Align the two possible meridian windings to outward shading normals.
  flip=(nn*v[f[:,0],3:6]).sum(1)<0
  f[flip]=f[flip][:,::-1]
  ix,tri=np.unique(f[valid].ravel(),return_inverse=True)
  p=v[ix,:3].copy();n=v[ix,3:6].copy()
  u=np.linalg.norm(n,axis=1)
  n[u<1e-8]=[0,0,1];n/=np.linalg.norm(n,axis=1)[:,None]
  assert np.isfinite(p).all() and np.isfinite(n).all()
  attrs={'POSITION':self.accessor(p,'VEC3',5126,True),'NORMAL':self.accessor(n,'VEC3',5126)}
  co=np.array(list(bytes.fromhex(hexcolor)))/255. if isinstance(hexcolor,str) else np.asarray(hexcolor)
  co=np.round(co**2.2,6).tolist()
  pbr=dict(baseColorFactor=co+[alpha],metallicFactor=float(metal),roughnessFactor=float(rough))
  if uv is not None and tex is not None:
   attrs['TEXCOORD_0']=self.accessor(np.asarray(uv[ix],'f4'),'VEC2',5126)
   pbr['baseColorTexture']={'index':tex}
  mat=dict(pbrMetallicRoughness=pbr,name=name,doubleSided=True)
  if alpha<1:mat['alphaMode']='BLEND'
  if mask:mat.update(alphaMode='MASK',alphaCutoff=.37)
  if emissive:mat['emissiveFactor']=[min(1,c*emissive) for c in co]
  mi=len(self.doc['materials']);self.doc['materials'].append(mat)
  small=len(ix)<65536
  ia=self.accessor(tri.astype('u2' if small else 'u4'),'SCALAR',5123 if small else 5125)
  self.doc['scenes'][0]['nodes'].append(mi)
  self.doc['nodes'].append(dict(name=name,mesh=mi))
  self.doc['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=ia,material=mi)]))
 def write(self):
  self.doc['buffers'][0]['byteLength']=len(self.buf)
  js=json.dumps(self.doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
  self.buf+=bytes(-len(self.buf)%4)
  glb=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(self.buf),len(js),0x4e4f534a)+js+struct.pack('<II',len(self.buf),0x004e4942)+self.buf
  (R/'examples'/(id+'.glb')).write_bytes(glb)
  print(id,len(self.doc['meshes']),len(glb),'bytes')
g=GLB()
def plank(name,cx,cy,z,w,h,color,mat,**kw):
 v=np.array([[cx-w/2,cy-h/2,z],[cx+w/2,cy-h/2,z],[cx+w/2,cy+h/2,z],[cx-w/2,cy+h/2,z]])
 v=np.column_stack((v,np.tile([0,0,1],(4,1))))
 g.obj(name,v,[[0,1,2],[0,2,3]],color,uv=np.array([[0,1],[1,1],[1,0],[0,0]]),tex=mat,**kw)
def png(im):
 s=io.BytesIO();im.save(s,format='PNG');return g.tex(s.getvalue())
def night():
 # Construct mesh equivalents for the dimensions in the original radio SDF.
 sys.path.insert(0,str(O/'src'))
 from radio import texscreen
 def box(name,x,y,z,w,h,d,rad,co,metal=.15):
  pts=[]
  for i in range(4):
   a=np.linspace(i*np.pi/2,(i+1)*np.pi/2,14)
   pts.extend([[(1 if i in (0,3) else -1)*(w/2-rad)+rad*np.cos(t),(1 if i<2 else -1)*(h/2-rad)+rad*np.sin(t),np.cos(t),np.sin(t)] for t in a])
  vs=[];ix=[];m=len(pts);be=min(rad*.55,d*.25,4)
  for j,a in enumerate([*np.linspace(-np.pi/2,0,5),*np.linspace(0,np.pi/2,5)]):
   for n,(px,py,nx,ny) in enumerate(pts):
    vs.append([x+px-nx*be*(1-np.cos(a)),y+py-ny*be*(1-np.cos(a)),z+(d/2-be)*(1 if j>=5 else -1)+be*np.sin(a),nx*np.cos(a),ny*np.cos(a),np.sin(a)])
    if j:
     c=m*j+n;b=m*j+(n+1)%m;ix.extend([[c-m,b-m,b],[c-m,c,b]])
  for n in range(1,m-1):ix.extend([[0,n+1,n],[m*9,m*9+n,m*9+n+1]])
  g.obj(name,vs,ix,co,.42,metal)
 box('case',0,0,0,216,122,60,11,'fb6b24')
 box('seam',0,0,-5,216.25,122.25,2.4,11,'652336')
 for i,(x,r,z,h,c) in enumerate([(-50,49,30,4,'ffd173'),(-50,47,30,6,'241c2d'),(-50,44,30,8,'363140'),(73,21,31,6,'34253a'),(73,18.8,35,10,'b28a61'),(73,17.8,37,14,'ffdb88')]):
  box('radial'+str(i),x,0 if i<3 else -28,z,2*r,2*r,h,r,c,.22)
 box('knobmark',73,-16,44.3,2.7,9,.74,.9,'512630')
 box('power',-61,65,10,30,12,16,4,'ecd28f')
 for i in range(2):
  box('top'+str(i),i*20-16,65,10,15,8,13,2,'584960')
  box('foot'+str(i),i*138-69,-62,0,36,8,38,4,'32213b')
  box('key'+str(i),15+18*i,-36,33,16,10,6,4,'3a3247')
  box('minus'+str(i),15+18*i,-36,36.1,7,1.5,.5,.55,'ffe5a6')
 box('plus',33,-36,36.1,1.5,7,.5,.55,'ffe5a6')
 box('screen',49,24,30,94,48,5,6,'281f33')
 paint=texscreen(88.8,1,2,.56)
 plank('display',49,24,32.64,89,42,'ffffff',png(paint.crop((225,32,403,116))),rough=.47,metal=0,emissive=.14)
 plank('face',0,0,30.14,216,122,'ffffff',png(paint),rough=.47,metal=0,mask=True)
 # Indexed rows of speaker perforations.
 v=[];f=[]
 for j in range(-11,12):
  for i in range(-11,12):
   x=(i+.5*(j%2))*3.65;y=j*3.65
   if x*x+y*y>42**2:continue
   n=len(v)
   for a in np.arange(10)*2*np.pi/10:v.append([x-50+1.37*np.cos(a),y+1.37*np.sin(a),34.08,0,0,1])
   for a in range(1,9):f.append([n,n+a,n+a+1])
 g.obj('grille',v,f,'0c0a19',.7,.01)
 box('aerialbase',-82,63,-17,18,10,18,5,'493c49')
 for i,(s,e,r) in enumerate([(0,63,2.6),(62,115,1.7),(113,118,3.0)]):
  v=[];f=[]
  for j,h in enumerate([s,e]):
   for k in range(24):
    a=k*np.pi/12;x=.851*np.cos(a);y=.525*np.cos(a);z=np.sin(a)
    v.append([-82-.525*h+x*r,66+.851*h+y*r,-17+z*r,x,y,z])
    if j:
     u=k;t=(k+1)%24;f.extend([[u,t,t+24],[u,t+24,u+24]])
  g.obj('antenna'+str(i),v,f,'d8d5cf',.24,.72)
night()
g.write()

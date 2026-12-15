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
def melo():
 html=(O/'Melo.html').read_text('utf8')
 a=html.index('function buildPlayer()')
 b=html.index('function makeProgram(',a)
 script='const PI=Math.PI,TAU=PI*2,cos=Math.cos,sin=Math.sin,mix=(x,y,u)=>x+(y-x)*u;\n'+html[a:b]+"""
 const [v,f]=buildPlayer();
 const fs=require('fs');fs.writeFileSync('v.dat',Buffer.from(v.buffer));fs.writeFileSync('f.dat',Buffer.from(f.buffer));"""
 with tempfile.TemporaryDirectory() as t:
  sp.run(['node','-e',script],cwd=t,check=True)
  v=np.fromfile(Path(t)/'v.dat','f4').reshape(-1,7);f=np.fromfile(Path(t)/'f.dat','u4').reshape(-1,3)
 co='c6c8cd f7f6f6 22222a ff5521 15151c 191925 b1b5bf bfc0c6 a7a9b0 303035 c0c1c9 53535a d9d9e1 ff4a11 ffffff'.split()
 for mi,col in enumerate(co):
  mat=f[v[f[:,0],6]==mi]
  if not mat.size:continue
  g.obj('melo_'+str(mi),v,mat,col,.27,.62 if mi in (0,1,6,7,8,10,12) else .16)
melo()
g.write()

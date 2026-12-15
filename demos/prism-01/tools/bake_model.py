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
def prism():
 from PIL import Image
 d=np.load(O/'work'/'scene.npz')
 mats=d['arr_0']
 names='black blk board gr co warm ti alu bright steel zinc rim rubber white ceramic ink blackink engrave etch dial spin led pilot red dot pcb gate dark glass glass2 gloss sensor trace bar'.split()
 mask=Image.open(O/'work'/'decals.png').convert('L')
 ink=Image.new('RGBA',mask.size,'white');ink.putalpha(mask)
 tex=png(ink)
 for k in [1,3,5]:
  v=d['arr_'+str(k)];f=d['arr_'+str(k+1)]
  v[:,:3]/=25
  key=(v[f[:,0],6]+100*v[f[:,0],7]).astype(int)
  for code in np.unique(key):
   part,mi=map(int,divmod(code,100));name=names[mi];c=mats[mi]
   tone=c[:3];alpha=.27 if mi in (28,29) else 1
   if name=='dot':
    # Keep a stable lit meter on the standalone mesh.
    vu=v[f[:,0],8:10];a=vu[:,0];b=vu[:,1]
    visible=(abs(b-5)<1.35+3.2*(np.sin(a*.49)+1)*.5)
    for side in [0,1]:
     inds=f[(key==code)&visible&((a>30)==side)]
     g.obj('L%d_dot%d'%(part,side),v,inds,'ff2935' if side else 'e6f3ff',.35,.05,emissive=.85)
    continue
   decal=c[-1]==1
   g.obj('L%d_%s'%(part,name),v,f[key==code],tone,max(.17,c[3]),min(.82,c[4]),alpha,v[:,8:10] if decal else None,tex if decal else None,.6 if name in ['led','red','pilot','sensor'] else 0,mask=decal)
prism()
g.write()

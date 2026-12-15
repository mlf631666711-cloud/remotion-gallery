"""Rebuild the film and deliverables in this project."""
from pathlib import Path
import sys, subprocess
root=Path(__file__).resolve().parent
for name in ('frames','test','deliver'):
    (root/name).mkdir(exist_ok=True)
for name in ('film','sound','poster','encode'):
    print('Rendering',name,flush=True)
    subprocess.run([sys.executable,str(root/'src'/(name+'.py'))],cwd=root,check=True)


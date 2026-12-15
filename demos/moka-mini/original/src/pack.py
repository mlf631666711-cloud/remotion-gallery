"""Bundle the finished movie and editable material. All file names are relative."""
from pathlib import Path
import zipfile as z, hashlib, json, os
P=Path(__file__).resolve().parent.parent
os.chdir(P)
qa=json.loads(Path('proof/MOKA-MINI-QA.json').read_text())
assert hashlib.sha256(Path('MOKA-MINI.mp4').read_bytes()).hexdigest()==qa['sha256']
want=[Path(x) for x in ['MOKA-MINI.mp4','MOKA-MINI.png','MOKA-MINI.blend','README.md','credits.md','proof/MOKA-MINI-QA.json']]
want+=list(Path('sound').glob('*.wav'))
want+=list(Path('src').glob('*.py'))
for i in [374700,373580,373053,818111,824112,832445,859767,539319,460242,697806]:
    want.append(next(Path('assets').glob(f'*-{i}.mp3')))
out=Path('MOKA-MINI-Studio.zip')
with z.ZipFile(out,'w',compression=z.ZIP_DEFLATED,compresslevel=5) as f:
    for name in want:
        f.write(name,'MOKA-MINI/'+name.as_posix(),compress_type=z.ZIP_STORED if name.suffix in ('.mp4','.mp3','.png','.blend') else z.ZIP_DEFLATED)
with z.ZipFile(out) as f:
    assert len(f.namelist())==len(want)
    assert f.testzip() is None
    assert hashlib.sha256(f.read('MOKA-MINI/MOKA-MINI.mp4')).hexdigest()==qa['sha256']
print('OK',len(want),'files.',out.stat().st_size)

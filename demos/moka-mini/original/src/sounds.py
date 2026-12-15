import pathlib,requests,concurrent.futures,re
def fetch(pair):
    who,i=pair.split(':')
    if pathlib.Path(f'assets/{who}-{i}.mp3').exists():return
    url=f'https://freesound.org/people/{who}/sounds/{i}/'
    try:
        res=requests.get(url,timeout=15)
        print(url,res.status_code, len(res.content),flush=True)
        src=re.findall(r'https://[^ "<]*?previews/\d+/\d+_\d+-hq\.mp3',res.text)
        if src:
            r=requests.get(src[0],timeout=25)
            print(src[0],r.status_code,len(r.content),flush=True)
            if r.status_code==200 and len(r.content)>3000: open(f'assets/{who}-{i}.mp3','wb').write(r.content)
    except Exception as ex:print(str(ex))
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as p:list(p.map(fetch,['derjuli:824112','bassimat:832445','bassimat:859767','sgossner:374700','sgossner:373580','sgossner:373053','DustyWind:697806','RobinMetzler:539319','TheHiraHira:460242','The83Project:818111']))

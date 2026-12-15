# Execute the scene modules in stage coordinates and bake all animation keys.
for mod in ['machine','props','cafe','light','motion']:
    script=ROOT/'src'/(mod+'.py')
    exec(compile(script.read_text(encoding='utf-8-sig'),str(script),'exec'))
if 'save' in A:
    sys.path.insert(0,str(ROOT/'src'))
    from editor import prepare
    prepare(S)
def go():
    if len(A)<3:return
    folder,percent,spp=A[:3]; out=ROOT/folder;out.mkdir(exist_ok=True)
    R.resolution_percentage=int(percent);C.samples=int(spp)
    if 'fast' in A:
        C.denoiser='OPTIX'; C.max_bounces=3
    frames=[]
    for word in A[3:]:
        if word.isnumeric():frames.append(int(word))
        elif '-' in word:frames+=list(range(int(word.split('-')[0]),int(word.split('-')[1])+1))
    print(f'Built {len(bpy.data.objects)} objects',flush=True)
    for f in frames:
        file=out/f'MOKA_{f:04}.png'
        if 'skip' in A and file.exists():continue
        t0=time.time();S.frame_set(f);R.filepath=str(file)
        bpy.ops.render.render(write_still=True)
        print('exposure %d  %.2fs' %(f,time.time()-t0),flush=True)
go()

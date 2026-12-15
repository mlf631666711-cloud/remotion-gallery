"""Open a clean .blend or run this after building the stage."""
import bpy, os
from pathlib import Path
base=Path(__file__).resolve().parent.parent
def prepare(scene):
    scene.render.fps=12;scene.render.fps_base=1.0
    scene.render.filepath='//frames/MOKA_'
    scene.render.use_sequencer=False
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.compression=16
    scene.render.use_file_extension=True
    scene.cycles.samples=16
    scene.sync_mode='AUDIO_SYNC'
    scene.frame_set(267)
    seq=scene.sequence_editor_create()
    for j,(name,title,tag) in enumerate([('01_Xylophone','01  ·  晨光小调  /  木琴与伴奏','COLOR_04'),('02_Props','02  ·  豆子、拨杆与杯碟','COLOR_02'),('03_Espresso','03  ·  咖啡机与水声','COLOR_05')]):
        track=base/'sound'/(name+'.wav')
        if not track.is_file(): continue
        if not seq.strips.get(title):
            a=seq.strips.new_sound(title,str(track),j+1,0)
        else:
            a=seq.strips[title]
        a.show_waveform=True
        a.color_tag=tag
        a.select=False
        if bpy.data.filepath:a.sound.filepath=bpy.path.relpath(str(track),start=os.path.dirname(bpy.data.filepath))
        a.volume=1.0
    for j,(cue,cn) in enumerate(zip(sorted(scene.timeline_markers,key=lambda t:t.frame),['三颗豆子','小机器登场','豆仓','小杯就位','拨杆与表针','第一滴','萃取','回到碟子上','心形奶泡','早安，MOKA-MINI'])):
        cue.name='%02d   /   %s'%(j+1,cn)
    for c in bpy.data.collections:
        try:c.color_tag='COLOR_0'+str([3,4,5,5,5,3,2,1,4,2,3,6][int(c.name[:2])])
        except:pass
    for space in [ar.spaces.active for screen in bpy.data.screens for ar in screen.areas if ar.type=='VIEW_3D']:
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=10.0
        space.shading.type='SOLID'
        space.shading.light='STUDIO'
        space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
        space.shading.curvature_ridge_factor=.65
        space.overlay.show_overlays=False
    scene.camera.data.passepartout_alpha=1.
    scene.camera.data.display_size=.37
    scene['Project']='MOKA-MINI  |  A Little Cup of Sun'
    scene['Edit']='0 – 287    /    12 fps    /    24 s'
    scene['Lighting']='PL15, PL05 and PL01 adapted for a miniature kitchen.'
    scene['Audio']='Original score with live mallet, bass and ukulele samples + coffee machine and kitchen Foley. See credits.md.'
    title='MOKA-MINI  |  使用说明'
    note=bpy.data.texts.get(title) or bpy.data.texts.new(title)
    note.clear()
    note.write('''MOKA-MINI   /   晨光小调

0 至 287 帧，12 fps，全长 24 秒。打开工程停在第 267 帧，回到第 0 帧即可从开头播放。
时间线标记对应十个镜头。默认工作台预览按材质着色，按 F12 可查看带灯光、浅景深与粘土肌理的渲染。
摄影机逐帧记录构图和焦点。切镜处请按整数帧播放。
机身、招牌的文字各有浅色字面和深色衬字，修改名称时请同时更新两层。
音序编辑器中保留木琴配乐、道具拟音、咖啡机实录三条独立音轨。
成片后期调色、胶片颗粒以及 24 fps 封装在工程旁的 src/finish.py 中完成。
''')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    print('Studio |',len(scene.objects),'objects,',[(s.name,s.sound.packed_file is not None,s.frame_final_duration)for s in seq.strips],flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'MOKA-MINI.blend'),compress=True)
if __name__=='__main__':prepare(bpy.context.scene)

"""Rebuild the local 30 s non-linear edit. Run with Blender 5.2, --background --factory-startup -P."""
from pathlib import Path
import sys,bpy
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from scene import ROOT,CUTS,FPS
dest=ROOT/'project'
movie=dest/'SHANLAN-clean.mp4'
assert movie.exists()
bpy.ops.wm.read_factory_settings(use_empty=True,app_template='Video_Editing')
s=bpy.context.scene
s.name="山岚 · SHANLAN"
bpy.context.preferences.filepaths.save_version=0
r=s.render
s.frame_start=1;s.frame_end=900
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.sequencer_colorspace_settings.name='sRGB'
r.resolution_x=3840;r.resolution_y=2160;r.resolution_percentage=100
r.fps=FPS;r.fps_base=1.0
r.use_sequencer=True
s.sync_mode='AUDIO_SYNC'
s.audio_volume=1.
editor=s.sequence_editor_create()
strips=editor.strips
for channel,(name,f) in enumerate([('琴 · 泛音','Qin'),('水 · 溪流','Stream'),('风 · 疏窗','Wind')],start=1):
    sound=strips.new_sound(name, str(ROOT/'audio'/(f+'.wav')),channel,1)
    sound.volume=10**(-1.8/20.)
    sound.show_waveform=True
    sound.select=False
labels=['风过疏窗','瓷影','灯起','初雾','一缕成岚','山岚 · SHANLAN']
for j,(st,end) in enumerate(zip(CUTS,CUTS[1:])):
    k=1+round(FPS*st)
    s.timeline_markers.new(labels[j],frame=k)
    ch=4+j%2
    # Trim first, then move into the designated track to preserve every source frame.
    clip=strips.new_movie(f'{j+1:02}  {labels[j]}',str(movie),ch,1,fit_method='ORIGINAL')
    clip.frame_offset_start=round(FPS*st)
    clip.frame_offset_end=900-round(FPS*end)
    clip.channel=ch
    clip.select=False
    assert clip.frame_final_start==k and clip.frame_final_end==1+round(FPS*end),(j,clip.frame_final_start,clip.frame_final_end)
def plate(label,shot,keys):
    t=1+round(CUTS[shot]*FPS)
    slide=strips.new_image(label,str(dest/f'title-{shot}.png'),6,t,fit_method='ORIGINAL')
    slide.frame_final_duration=round((CUTS[shot+1]-CUTS[shot])*FPS)
    slide.blend_type='ALPHA_OVER'
    for sec,opacity in keys:
        slide.blend_alpha=opacity
        slide.keyframe_insert(data_path='blend_alpha',frame=1+sec*FPS)
    slide.select=False
plate('题字 · 风过疏窗',0,[(0,0),(.55,0),(1.82,1),(3.53,1),(4.55,0)])
plate('题字 · 一缕成岚',4,[(18.8,0),(19.04,0),(20.06,1),(22.37,1),(23.43,0)])
plate('落款 · 山岚',5,[(23.60,0),(23.95,0),(25.43,1),(30,1)])
for channel,label in enumerate(['琴音','流水','风声','产品 A','产品 B','题字及落款'],1):
    try:editor.channels[channel].name=label
    except Exception:pass
s.frame_set(822)
s.render.filepath='//SHANLAN-edit-'
if hasattr(r.image_settings,'media_type'): r.image_settings.media_type='VIDEO'
r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4'
r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='HIGH'
r.ffmpeg.audio_codec='AAC'
r.ffmpeg.audio_bitrate=320
r.ffmpeg.audio_mixrate=48000
for area in bpy.context.screen.areas:
    if area.type=='SEQUENCE_EDITOR':
        space=area.spaces.active
        if space.view_type=='PREVIEW':
            try:space.render_size='PROXY_50'
            except Exception:pass
        # No user-interface operators are needed in background mode.
for strip in editor.strips:
    print(strip.name,strip.channel,strip.frame_final_start,strip.frame_final_end)
assert len(editor.strips)==12
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'SHANLAN.blend'),relative_remap=True,compress=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'SHANLAN.blend'),compress=True)
# Verify decoded image, alpha and local links on the last shot.
r.resolution_percentage=25
if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='IMAGE'
r.image_settings.file_format='PNG'
r.filepath=str(ROOT/'review'/'timeline.png')
bpy.ops.render.render(write_still=True)

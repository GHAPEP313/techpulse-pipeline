"""mix.py out_dir voice.wav : add synthesized SFX under the voice and mux with the video."""
import sys, os, json, subprocess
sys.path.insert(0,os.path.dirname(__file__))
import sfx
d,voice,bounds=sys.argv[1],sys.argv[2],json.load(open(sys.argv[3]))
sfx.build(bounds,bounds[-1][1],os.path.join(d,'sfx.wav'))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',voice,'-i',os.path.join(d,'sfx.wav'),'-filter_complex','[1:a]volume=0.55[s];[0:a][s]amix=inputs=2:duration=first:normalize=0',os.path.join(d,'mix.wav')],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',os.path.join(d,'video_only.mp4'),'-i',os.path.join(d,'mix.wav'),'-c:v','copy','-c:a','aac','-shortest',os.path.join(d,'final.mp4')],check=True)

"""Render a job: python render.py jobs/<id> [voice.wav] [--frames A B]
Voice: the Charon audio file supplied by the user (input, never generated here).
Without a voice file, a silent placeholder is built (dry run) so the pipeline can be tested."""
import sys, os, json, subprocess, re
sys.path.insert(0,os.path.dirname(__file__))
import eng, template, sfx
job_dir=sys.argv[1]; job=json.load(open(os.path.join(job_dir,'script.json')))
caps=[l['cap'] for l in job['lines']]
voice=sys.argv[2] if len(sys.argv)>2 and not sys.argv[2].startswith('--') else None
out_dir=os.path.join('out',os.path.basename(job_dir)); os.makedirs(out_dir,exist_ok=True)
if not voice:
    dur=sum(max(2.5,len(c)*0.075) for c in caps)
    voice=os.path.join(out_dir,'placeholder.wav')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=24000:cl=mono','-t',f'{dur:.2f}',voice],check=True)
    print('DRY RUN: silent placeholder voice',round(dur,1),'s')
scene=template.make(job)
if '--frames' in sys.argv:
    i=sys.argv.index('--frames'); os.environ['FR0']=sys.argv[i+1]; os.environ['FR1']=sys.argv[i+2]
video=os.path.join(out_dir,'video_only.mp4' if not os.environ.get('FR0') else f"seg_{os.environ['FR0']}.mp4")
eng.render(voice,caps,scene,video,job.get('source',''))
if not os.environ.get('FR0'):
    json.dump({k:job.get(k) for k in ('title','description','tags','source')},open(os.path.join(out_dir,'metadata.json'),'w'),ensure_ascii=False,indent=1)
    subprocess.run([sys.executable,os.path.join(os.path.dirname(__file__),'mix.py'),out_dir,voice,video+'.bounds.json'],check=True)
    print('done',os.path.join(out_dir,'final.mp4'))

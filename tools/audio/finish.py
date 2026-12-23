"""Signal sanity check, then compress the score to Ogg Vorbis."""
import wave,numpy as np,glob,os,subprocess
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../EclipsedBloodlines/Assets/Resources/Audio'); bad=0
for f in sorted(glob.glob(B+'/music/*.wav'))+sorted(glob.glob(B+'/sfx/*.wav')):
    w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768; r=np.sqrt((x**2).mean()); n=os.path.basename(f)
    if w.getnchannels()==2: q=x.reshape(-1,2).mean(1); s=len(q)//12; print(f'{n:18s} rms {r:.3f} by section',' '.join(f'{np.sqrt((q[i*s:(i+1)*s]**2).mean()):.2f}' for i in range(12)),'seam %.3f'%abs(q[0]-q[-1]))
    if r<.004 or not np.isfinite(r): bad+=1; print('QUIET',n,r)
    if 'music' in f: w.close(); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-c:a','libvorbis','-q:a','5',f[:-4]+'.ogg'],check=True); os.remove(f)
print('bad',bad)

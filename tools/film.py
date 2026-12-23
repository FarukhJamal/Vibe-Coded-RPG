"""Plays the reel in the built game, which records its own picture and sound. python tools/film.py out.mp4"""
import os, subprocess, sys
root=os.getcwd(); env=dict(os.environ, EB_ARGS="film", EB_TRACE=root+"/Logs/film.log", EB_SAVES=root+"/Logs/saves_bench")
if os.path.exists("Logs/film.log"): os.remove("Logs/film.log")
g=subprocess.run([root+"/Build/Windows/EclipsedBloodlines.exe","-ebbench","-screen-fullscreen","0","-screen-width","1280","-screen-height","720","-logFile",root+"/Logs/player.log"],env=env,cwd=root,timeout=300)
rate=open("Logs/reel_rate.txt").read().strip()
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","Logs/reel_v.mp4","-f","f32le","-ar",rate,"-ac","2","-i","Logs/reel_a.f32","-c:v","copy","-c:a","aac","-b:a","160k","-shortest",sys.argv[1]],check=True)
for f in ("reel_v.mp4","reel_a.f32","reel_rate.txt"): os.remove("Logs/"+f)
print("game exit",g.returncode)

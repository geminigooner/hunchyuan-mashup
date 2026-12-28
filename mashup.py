#!/usr/bin/env python3
"""Hunchyuan mashup pipeline: sentence-mix splicer.
Drop clips in clips/, edit config.json timestamps (ms), run: python3 mashup.py
Uses ffmpeg only (no demucs/whisperx - sandbox is 1CPU/1GB).
Steps: cut word from donor, time-stretch+pitch to fit gap, mute gap in base,
overlay donor word + geiger hum + drum loop, optional mux onto bus video.
"""
import json, subprocess, pathlib, sys
ROOT=pathlib.Path(__file__).parent; CLIPS=ROOT/"clips"; OUT=ROOT/"out"; OUT.mkdir(exist_ok=True)
def run(cmd): print("+"," ".join(map(str,cmd))); subprocess.run(cmd,check=True)
def dur(p):
    r=subprocess.run(["ffprobe","-v","quiet","-show_entries","format=duration","-of","csv=p=0",str(p)],capture_output=True,text=True)
    return float(r.stdout.strip())
def main():
    cfg=json.loads((ROOT/"config.json").read_text())
    base=CLIPS/cfg["base"]; donor=CLIPS/cfg["donor"]
    g0,g1=[x/1000 for x in cfg["gap_ms"]]; d0,d1=[x/1000 for x in cfg["donor_word_ms"]]
    gap=g1-g0; word=d1-d0; tempo=word/gap
    # 1. cut donor word, time-stretch to gap, pitch shift semitones
    semi=cfg.get("pitch_semitones",0); rate=2**(semi/12)
    run(["ffmpeg","-y","-ss",str(d0),"-to",str(d1),"-i",str(donor),
         "-af",f"atempo={tempo:.4f},asetrate=44100*{rate:.4f},aresample=44100,atrim=0:{gap:.3f}",
         str(OUT/"word.wav")])
    # 2. mute gap in base
    run(["ffmpeg","-y","-i",str(base),"-af",f"volume=enable='between(t,{g0},{g1})':volume=0",str(OUT/"base_muted.wav")])
    # 3. overlay word at gap + optional layers
    inputs=["-i",str(OUT/"base_muted.wav"),"-i",str(OUT/"word.wav")]
    filt=f"[1]adelay={int(g0*1000)}|{int(g0*1000)}[w];[0][w]amix=inputs=2:duration=first:dropout_transition=0"
    n=2
    for layer in cfg.get("layers",[]):
        inputs+=["-stream_loop","-1","-i",str(CLIPS/layer["file"])]
        filt+=f";[{n}]volume={layer.get('gain_db',0)}dB[l{n}]"
        n+=1
    if n>2:
        filt=";".join([filt.split(";")[0]]+filt.split(";")[1:])  # keep simple chain below
        # rebuild mix with layers
        parts=[f"[1]adelay={int(g0*1000)}|{int(g0*1000)}[w]"]
        labels="[0][w]"
        for i,layer in enumerate(cfg.get("layers",[]),start=2):
            parts.append(f"[{i}]volume={layer.get('gain_db',0)}dB[l{i}]"); labels+=f"[l{i}]"
        filt=";".join(parts)+f";{labels}amix=inputs={n}:duration=first:dropout_transition=0,alimiter=limit=0.95"
    run(["ffmpeg","-y"]+inputs+["-filter_complex",filt,"-t",str(dur(base)),str(OUT/"mashup.wav")])
    # 4. optional bus video mux
    if cfg.get("video"):
        run(["ffmpeg","-y","-i",str(CLIPS/cfg["video"]),"-i",str(OUT/"mashup.wav"),
             "-map","0:v","-map","1:a","-c:v","copy","-shortest",str(OUT/"mashup_bus.mp4")])
    print("done:",OUT/"mashup.wav")
if __name__=="__main__": main()

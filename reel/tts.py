"""구글 클라우드 TTS로 장면별 나레이션을 만들고 장면 길이를 맞춘다.
python3 tts.py <script.txt> <outdir> <최소길이 쉼표목록 예: 3.2,4.2,5,4,3.8>
script.txt: 한 줄 = 한 장면. 숫자는 읽는 그대로 한글로 쓴다(예: 일 점 사팔 퍼센트).
API 키는 코드에 넣지 않는다. 환경의 네트워크 시크릿이 texttospeech.googleapis.com 요청에 X-Goog-Api-Key 헤더를 붙여 준다.
출력: <outdir>/narr.wav(전체), <outdir>/durs.json(장면 길이), 실패 시 종료코드 2와 오류 전문."""
import sys, json, base64, subprocess, urllib.request, urllib.error
from pathlib import Path
lines=[l.strip() for l in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines() if l.strip()]
out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True); mins=[float(x) for x in sys.argv[3].split(',')]
API='https://texttospeech.googleapis.com/v1'
def call(path,body=None):
    req=urllib.request.Request(API+path,data=json.dumps(body).encode() if body else None,headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        sys.stderr.write(f'HTTP {e.code} {path}: {e.read().decode(errors="replace")}\n'); sys.exit(2)
    except Exception as e:
        sys.stderr.write(f'연결 실패 {path}: {e!r}\n'); sys.exit(2)
names=[v['name'] for v in call('/voices?languageCode=ko-KR').get('voices',[])]
pref=['ko-KR-Chirp3-HD-Kore','ko-KR-Chirp3-HD-Aoede','ko-KR-Chirp3-HD-Leda']
voice=next((n for n in pref if n in names),None) or next((n for n in names if 'Chirp3-HD' in n),None) or next((n for n in names if 'Neural2' in n),None) or next((n for n in names if 'Wavenet' in n),None) or names[0]
print('voice',voice)
ds=[]
for i,t in enumerate(lines):
    r=call('/text:synthesize',{'input':{'text':t},'voice':{'languageCode':'ko-KR','name':voice},'audioConfig':{'audioEncoding':'LINEAR16','sampleRateHertz':44100,'speakingRate':1.1}})
    raw=out/f'{i}.wav'; raw.write_bytes(base64.b64decode(r['audioContent']))
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(raw)]))
    ds.append(round(max(mins[i] if i<len(mins) else 3.5,0.35+d+0.45),2))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(raw),'-af',f'adelay=350|350,apad,atrim=0:{ds[-1]},aresample=44100,pan=stereo|c0=c0|c1=c0',str(out/f'p{i}.wav')],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error']+sum([['-i',str(out/f'p{i}.wav')] for i in range(len(lines))],[])+['-filter_complex',f'concat=n={len(lines)}:v=0:a=1,loudnorm=I=-16:TP=-1.5','-ar','44100',str(out/'narr.wav')],check=True)
(out/'durs.json').write_text(json.dumps(ds)); print('durs',ds,sum(ds))

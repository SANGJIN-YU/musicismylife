"""릴스 애니메이션 촬영: python3 film.py <page.html> <durs.json|-> <out.mp4> [stills]
page.html의 scenes 배열을 그대로 쓰되 durs.json(초 단위 리스트)이 있으면 장면 길이를 덮어쓴다.
fonts는 이 파일 옆 fonts/node_modules/@fontsource 에서 읽는다(npm i @fontsource/noto-sans-kr @fontsource/black-han-sans).
출력은 1080x1920 30fps H.264 무음 영상. stills를 붙이면 장면별 정지 화면 k0.png.. 만 만든다."""
import sys, json, subprocess, shutil, os
from pathlib import Path
try:
    from playwright.sync_api import sync_playwright
except ModuleNotFoundError:
    subprocess.run([sys.executable,'-m','pip','install','-q','playwright'],check=True); from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent; FS=HERE/'fonts'/'node_modules'/'@fontsource'
src,durs,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]); stills='stills' in sys.argv[4:]
links=''.join(f'<link rel="stylesheet" href="file://{FS/c}">' for c in ['noto-sans-kr/500.css','noto-sans-kr/700.css','noto-sans-kr/900.css','black-han-sans/index.css'] if (FS/c).exists())
page=out.with_suffix('.page.html'); page.write_text(src.read_text(encoding='utf-8').replace('<!--FONTS-->',links),encoding='utf-8')
chrome=next((c for c in ['/usr/bin/google-chrome','/opt/pw-browsers/chromium',shutil.which('google-chrome') or '',shutil.which('chromium') or ''] if c and os.path.exists(c)),None)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=chrome,args=['--allow-file-access-from-files'])
    g=b.new_page(viewport={'width':1080,'height':1920}); g.goto(page.as_uri())
    if durs!='-':
        ds=json.load(open(durs)); g.evaluate(f'(()=>{{const d={ds};scenes.forEach((s,i)=>s[0]=d[i]);DUR=d.reduce((a,b)=>a+b,0)}})()')
    g.evaluate("async()=>{for(let t=0;t<DUR;t+=0.5){draw(t);await document.fonts.ready;await new Promise(r=>setTimeout(r,30))}}")
    D=g.evaluate('DUR')
    if stills:
        s=0
        for i,d in enumerate(g.evaluate('scenes.map(s=>s[0])')):
            g.evaluate(f'draw({s+d-0.15})'); g.screenshot(path=str(out.parent/f'k{i}.png')); s+=d
    else:
        tmp=out.with_name(out.stem+'.part.mp4')
        f=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(tmp)],stdin=subprocess.PIPE)
        for n in range(int(round(D*30))):
            g.evaluate(f'draw({n/30})'); f.stdin.write(g.screenshot(type='jpeg',quality=92))
        f.stdin.close(); f.wait()
        if f.returncode: sys.exit('ffmpeg 실패')
        tmp.rename(out); print(D)
    b.close()
page.unlink()

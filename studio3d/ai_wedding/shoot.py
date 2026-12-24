"""python3 shoot.py stills t1 t2 ...   |  python3 shoot.py clip start end out.mp4"""
import sys,subprocess,time,threading,http.server,functools,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT='/home/claude/work3d'; got=[]
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def log_message(s,*a): pass
    def do_POST(s):
        n=int(s.headers['Content-Length']); got.append(s.rfile.read(n)); s.send_response(200); s.send_header('Content-Length','0'); s.end_headers()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); port=srv.server_port; threading.Thread(target=srv.serve_forever,daemon=True).start()
FPS=30
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-networking'])
    pg=b.new_page(); pg.on('console',lambda m:print('JS',m.type,m.text[:600]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'ReadPixels' not in m.text else None); pg.on('pageerror',lambda e:print('ERR',str(e)[:900]))
    pg.goto(f'http://127.0.0.1:{port}/wedding/index.html'); pg.wait_for_function('window.ready',timeout=120000)
    if sys.argv[1]=='stills':
        for t in sys.argv[2:]:
            a=time.time(); pg.evaluate('t=>window.send(t,"/f")',float(t)); im=Image.frombytes('RGBA',(1080,1920),got.pop()).convert('RGB'); im.save(f'{ROOT}/wedding/s_{float(t):05.2f}.png',compress_level=1); print(t,round(time.time()-a,2),'s')
    elif sys.argv[1]=='chunks': print(pg.evaluate('window.chunks'))
    else:
        i0,i1=round(float(sys.argv[2])*FPS),round(float(sys.argv[3])*FPS); out=sys.argv[4]; tmp=out[:-4]+'.part.mp4'
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',tmp],stdin=subprocess.PIPE)
        a=time.time()
        for i in range(i0,i1):
            pg.evaluate('t=>window.send(t,"/f")',i/FPS); ff.stdin.write(got.pop())
            if (i-i0)%60==0: print(i,round(time.time()-a),flush=True)
        ff.stdin.close(); assert ff.wait()==0; import os; os.replace(tmp,out); print('done',out,round(time.time()-a))
    b.close()

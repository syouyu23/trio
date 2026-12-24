# ブラウザが描いた1コマずつ(RGBA)を受け取り、元動画に重ねて可逆に近い中間mp4へ
import http.server,subprocess,sys,threading
D,TRIO=sys.argv[1:3]; W,H,FPS=1280,720,30
v=TRIO+'/assets/nozomi.mp4'
def enc(part,start,dur):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-ss',str(start),'-t',str(dur),'-i',v,'-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-filter_complex',
     f"[0:v]fps={FPS},scale={W}:{H}:flags=lanczos,colorchannelmixer=rr=.88:gg=.88:bb=.88,hue=s=.92[b];[b][1:v]overlay=format=auto:eof_action=repeat:shortest=0,format=yuv420p",'-t',str(dur),'-c:v','libx264','-preset','veryfast','-crf','12',f'{D}/part{part}.mp4'],stdin=subprocess.PIPE)
P={}
class Q(http.server.SimpleHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def __init__(s,*a,**k): super().__init__(*a,directory=TRIO,**k)
    def log_message(s,*a): pass
    def do_GET(s):
        if s.path=='/bg.raw':
            b=open(D+'/bg.raw','rb').read(); s.send_response(200); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
        else: super().do_GET()
    def do_POST(s):
        n=int(s.headers['Content-Length']); a=s.path.strip('/').split('/')
        if a[0]=='frame':
            p=P[a[1]]; 
            while n: b=s.rfile.read(min(n,1<<20)); p.stdin.write(b); n-=len(b)
        else:
            b=s.rfile.read(n)
            if a[0]=='start': P[a[1]]=enc(a[1],a[2],a[3])
            elif a[0]=='end': P[a[1]].stdin.close(); print('part',a[1],'rc',P[a[1]].wait(),flush=True)
            elif a[0]=='wav': open(D+'/auto.wav','wb').write(b); print('wav',n,flush=True)
            elif a[0]=='quit': threading.Thread(target=srv.shutdown).start()
        s.send_response(200); s.send_header('Content-Length','2'); s.end_headers(); s.wfile.write(b'ok')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8797),Q); srv.serve_forever()

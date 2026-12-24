"""Provide an optional, local-only preview. All production pages remain static."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from functools import partial
import webbrowser, subprocess, sys, threading, time

root = Path(__file__).resolve().parent
url = 'http://127.0.0.1:18782/'

def state():
    return {p: p.stat().st_mtime_ns for folder in ('articles', 'assets') for p in (root/folder).rglob("*") if p.is_file()}

def rebuild():
    old=state()
    while True:
        time.sleep(1)
        try:
            new=state()
            if new!=old:
                old=new
                subprocess.run([sys.executable,'-X','utf8',str(root/'build.py')],cwd=root)
        except OSError as error:
            print(error)

if __name__=='__main__':
    try:
        server=ThreadingHTTPServer(('127.0.0.1',18782),partial(SimpleHTTPRequestHandler,directory=str(root/'site')))
    except OSError as error:
        print('无法启动预览。若已运行，请在原窗口刷新。',url,error)
        raise SystemExit(1)
    print('仅本机预览，修改文章后等一秒刷新浏览器。关闭此窗口停止预览。',url)
    threading.Thread(target=rebuild,daemon=True).start()
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

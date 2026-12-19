# -*- coding: utf-8 -*-
"""CDP 测试公共库：启动 headless Edge、连接、截图、真实鼠标键盘、日志收集。"""
import base64, json, os, subprocess, time, urllib.request
import websocket

EDGE = os.environ.get('EDGE') or r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, '_ud_shots')

class CDP:
    def __init__(self, port, ud, url, w=1000, h=700, autoplay=True):
        os.makedirs(ud, exist_ok=True)
        args=[EDGE,"--headless=new","--disable-gpu","--no-sandbox","--remote-debugging-port=%d"%port,
              "--user-data-dir="+ud,"--window-size=%d,%d"%(w,h)]
        if autoplay: args.append("--autoplay-policy=no-user-gesture-required")
        args.append("about:blank")
        self.proc=subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        tabs=None
        for _ in range(80):
            time.sleep(0.4)
            try:
                tabs=json.load(urllib.request.urlopen("http://127.0.0.1:%d/json"%port))
                if tabs: break
            except Exception: pass
        pages=[t for t in tabs if t.get("type")=="page"]
        self.ws=websocket.create_connection(pages[0]["webSocketDebuggerUrl"], timeout=30)
        self.mid=0
        self.logs=[]
        self.send("Runtime.enable"); self.send("Log.enable"); self.send("Page.enable")
        self.send("Emulation.setDeviceMetricsOverride", {"width":w,"height":h,"deviceScaleFactor":1,"mobile":False})
        self.send("Page.navigate", {"url":url})
    def _drain(self, msg):
        m=msg.get("method")
        if m in ("Runtime.consoleAPICalled","Runtime.exceptionThrown","Log.entryAdded"):
            self.logs.append(msg)
    def send(self, method, params=None, timeout=30):
        self.mid+=1
        self.ws.send(json.dumps({"id":self.mid,"method":method,"params":params or {}}))
        t0=time.time()
        while True:
            msg=json.loads(self.ws.recv())
            if msg.get("id")==self.mid:
                return msg.get("result", msg)
            self._drain(msg)
            if time.time()-t0>timeout: raise TimeoutError(method)
    def ev(self, expr, timeout=30):
        r=self.send("Runtime.evaluate", {"expression":expr,"returnByValue":True,"awaitPromise":True}, timeout=timeout)
        if "exceptionDetails" in r:
            return {"__exc": r["exceptionDetails"].get("text")}
        return r.get("result",{}).get("value")
    def pump(self, sec=0.3):
        self.ws.settimeout(0.2)
        t0=time.time()
        while time.time()-t0<sec:
            try: msg=json.loads(self.ws.recv())
            except Exception: continue
            self._drain(msg)
        self.ws.settimeout(30)
    def shot(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        r=self.send("Page.captureScreenshot", {"format":"png"})
        open(path,"wb").write(base64.b64decode(r["data"]))
    def move(self,x,y):
        self.send("Input.dispatchMouseEvent", {"type":"mouseMoved","x":x,"y":y,"button":"none","pointerType":"mouse"})
    def click(self,x,y,hold=0.1):
        self.move(x,y); time.sleep(0.05)
        self.send("Input.dispatchMouseEvent", {"type":"mousePressed","x":x,"y":y,"button":"left","buttons":1,"clickCount":1,"pointerType":"mouse"}); time.sleep(hold)
        self.send("Input.dispatchMouseEvent", {"type":"mouseReleased","x":x,"y":y,"button":"left","buttons":0,"clickCount":1,"pointerType":"mouse"})
    def key(self, code, key, down=True, vk=0):
        p={"type":"keyDown" if down else "keyUp","code":code,"key":key,"windowsVirtualKeyCode":vk,"nativeVirtualKeyCode":vk}
        self.send("Input.dispatchKeyEvent", p)
    def close(self):
        try: self.ws.close()
        except Exception: pass
        try: self.proc.terminate()
        except Exception: pass
    def dump_logs(self, tag=""):
        print("---- logs", tag, len(self.logs))
        for m in self.logs:
            mm=m.get("method"); p=m.get("params",{})
            if mm=="Runtime.consoleAPICalled":
                args=[str(a.get("value") if "value" in a else a.get("description")) for a in p.get("args",[])]
                print("  C", p.get("type"), " ".join(args)[:400])
            elif mm=="Log.entryAdded":
                e=p.get("entry",{}); print("  L", e.get("level"), e.get("text","")[:400])
            else:
                print("  E", json.dumps(p)[:300])
        self.logs.clear()

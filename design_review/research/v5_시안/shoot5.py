import subprocess,sys,os,concurrent.futures as cf
CH=r"C:/Program Files/Google/Chrome/Application/chrome.exe"
H=os.path.dirname(os.path.abspath(__file__));os.makedirs(os.path.join(H,"review"),exist_ok=True)
def one(arg):
    bid,_,an=arg.partition(":");an=an or "1"
    out=os.path.join(H,"review",bid+("" if an=="1" else "_a"+an)+".png")
    try: os.remove(out)
    except OSError: pass
    subprocess.run([CH,"--headless=new","--disable-gpu","--hide-scrollbars",f"--user-data-dir={H}/chprof_{bid}_{an}","--window-size=1600,1000","--virtual-time-budget=15000",f"--screenshot={out}",f"http://localhost:8731/v5/_p.html?sheet={bid}&alt={an}"],capture_output=True,timeout=120)
    return arg,os.path.exists(out)
ids=sys.argv[1:]
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(one,ids): print(*r)

#!/usr/bin/env python3
import json, os, re, subprocess, time, urllib.error, urllib.request
ENV=os.path.expanduser("~/.hermes/.env"); SITE=os.path.expanduser("~/.hermes/workspace/mision-julien")
REPO="mision-julien"; API="https://api.github.com"
TOK=re.search(r"^GITHUB_TOKEN=(.+)$",open(ENV).read(),re.M).group(1).strip().strip('"\'')
def api(path,method="GET",data=None):
    body=json.dumps(data).encode() if data is not None else None
    req=urllib.request.Request(API+path,method=method,data=body,
        headers={"Authorization":"Bearer "+TOK,"Accept":"application/vnd.github+json","User-Agent":"whale"})
    try:
        with urllib.request.urlopen(req,timeout=90) as r:
            raw=r.read(); return r.status,(json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw=e.read()
        try: return e.code,json.loads(raw)
        except Exception: return e.code,{"raw":raw[:150].decode("utf-8","ignore")}
st,me=api("/user"); LOGIN=me["login"]
st,r=api("/repos/%s/%s"%(LOGIN,REPO))
if st!=200:
    st,r=api("/user/repos","POST",{"name":REPO,"private":False,"description":"Mision","auto_init":False})
    print("repo creado:",st)
else: print("repo ya existia")
open(os.path.join(SITE,".nojekyll"),"w").close()
ask="/tmp/.ap_mision.sh"; open(ask,"w").write('#!/bin/sh\necho "$WHALE_T"\n'); os.chmod(ask,0o700)
env=dict(os.environ,GIT_ASKPASS=ask,GIT_TERMINAL_PROMPT="0",WHALE_T=TOK)
def run(c):
    r=subprocess.run(c,cwd=SITE,env=env,capture_output=True,text=True)
    if r.returncode!=0: print("FALLO"," ".join(c),r.stderr[-300:])
    return r.returncode==0
if not os.path.isdir(os.path.join(SITE,".git")): run(["git","init","-q","-b","main"])
run(["git","config","user.email","lapame10@gmail.com"]); run(["git","config","user.name","lapame10"])
subprocess.run(["git","remote","remove","origin"],cwd=SITE,capture_output=True)
run(["git","remote","add","origin","https://github.com/%s/%s.git"%(LOGIN,REPO)])
run(["git","add","-A"]); subprocess.run(["git","commit","-q","-m","Juego de candados"],cwd=SITE,env=env,capture_output=True)
print("push:",run(["git","push","-u","origin","main","--force"]))
st,r=api("/repos/%s/%s/pages"%(LOGIN,REPO))
if st==404:
    st,r=api("/repos/%s/%s/pages"%(LOGIN,REPO),"POST",{"source":{"branch":"main","path":"/"}})
    print("Pages:",st)
for i in range(12):
    st,r=api("/repos/%s/%s/pages"%(LOGIN,REPO))
    print(" estado:",r.get("status"))
    if r.get("status")=="built": break
    time.sleep(12)
print("URL:", "https://%s.github.io/%s/"%(LOGIN.lower(),REPO))

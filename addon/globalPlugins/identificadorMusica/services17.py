import addonHandler
addonHandler.initTranslation()
import json, urllib.request, urllib.parse, urllib.error, uuid, time, hmac, hashlib, base64, wave, io, subprocess, os

def redact(text,s):
    for k in ('key','user','audd','acr_key','acr_secret'):
        if s.get(k): text=text.replace(s[k],'[oculta]')
    return text

def redactReport(value,s):
    if isinstance(value,str): return redact(value,s)
    if isinstance(value,list): return [redactReport(v,s) for v in value]
    if isinstance(value,dict): return {redact(k,s):redactReport(v,s) for k,v in value.items()}
    return value

def rank(result,duration):
    rows=[]
    for item in result.get('results',[]):
        for rec in item.get('recordings',[]):
            if rec.get('title'):
                score=item.get('score',0); d=rec.get('duration'); delta=abs(d-duration) if isinstance(d,(int,float)) else float('inf')
                rows.append((delta>5,-score,delta,rec['title'],', '.join(a.get('name','') for a in rec.get('artists',[]))))
    seen=set(); out=[]
    for _,score,delta,title,artist in sorted(rows):
        k=(title.casefold(),artist.casefold())
        if k not in seen: seen.add(k); out.append((-score,title,artist))
    return out

def multipart(url,fields,name,audio,report):
    boundary=uuid.uuid4().hex; chunks=[]
    for k,v in fields.items():
        chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    chunks.extend([f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="audio.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode(),audio,f'\r\n--{boundary}--\r\n'.encode()])
    req=urllib.request.Request(url,data=b''.join(chunks),headers={'Content-Type':'multipart/form-data; boundary='+boundary,'User-Agent':'identificadorMusica/1.7.6'})
    try:
        with urllib.request.urlopen(req,timeout=35) as r: report['http_status']=r.status; return json.loads(r.read())
    except urllib.error.HTTPError as e: report['http_status']=e.code; raise RuntimeError('HTTP '+str(e.code)) from None

def lookup(service,path,s,report):
    with wave.open(path,'rb') as f:
        buf=io.BytesIO()
        with wave.open(buf,'wb') as w:
            w.setparams(f.getparams()); w.writeframes(f.readframes(f.getframerate()*10))
        audio=buf.getvalue()
    if service=='AudD':
        if not s.get('audd'): raise RuntimeError(_('AudD: token não configurado'))
        r=multipart('https://api.audd.io/',{'api_token':s['audd']},'file',audio,report)
        if r.get('status')!='success': raise RuntimeError('AudD: '+redact(str(r.get('error')),s))
        track=r.get('result') or {}; return [(None,track['title'],track.get('artist',''))] if track.get('title') else []
    host=s.get('acr_host','').strip(); key=s.get('acr_key'); secret=s.get('acr_secret')
    if not all((host,key,secret)): raise RuntimeError(_('ACRCloud: configuração incompleta'))
    host=host.removeprefix('https://').rstrip('/')
    if not host.endswith('.acrcloud.com') or '/' in host or '@' in host: raise RuntimeError(_('ACRCloud: servidor inválido'))
    ts=str(int(time.time())); sig=base64.b64encode(hmac.new(secret.encode(),('\n'.join(['POST','/v1/identify',key,'audio','1',ts])).encode(),hashlib.sha1).digest()).decode()
    r=multipart('https://'+host+'/v1/identify',{'access_key':key,'sample_bytes':len(audio),'timestamp':ts,'signature':sig,'data_type':'audio','signature_version':'1'},'sample',audio,report)
    status=r.get('status',{}); code=status.get('code'); report['service_code']=code
    if code==1001: return []
    if code!=0: raise RuntimeError('ACRCloud: '+redact(str(status),s))
    return [(None,t['title'],', '.join(a.get('name','') for a in t.get('artists',[]))) for t in r.get('metadata',{}).get('music',[]) if t.get('title')]

def media():
    script=os.path.join(os.path.dirname(__file__),'media.ps1')
    exe=os.path.join(os.environ.get('SystemRoot',r'C:\Windows'),'System32','WindowsPowerShell','v1.0','powershell.exe')
    r=subprocess.run([exe,'-NoProfile','-NonInteractive','-File',script],capture_output=True,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode: raise RuntimeError(_('Não foi possível consultar os metadados do Windows.'))
    data=json.loads(r.stdout.decode('utf-8-sig')); return data['title'],data.get('artist','')

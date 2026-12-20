import globalPluginHandler, scriptHandler, ui, tones, gui, wx, config, globalVars, core
import datetime
import os, json, threading, tempfile, subprocess, shutil, urllib.request, urllib.parse, urllib.error, wave, struct, math
from .capture import capture, microphones
from . import services17
import addonHandler
addonHandler.initTranslation()

class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    scriptCategory=_('Identificador de Músicas')
    def __init__(self):
        super().__init__()
        self.busy=False; self.signalTimer=None; self.cancel=threading.Event(); self.dead=False; self.item=None
        self.processLock=threading.Lock(); self.process=None
        self.diagnostics=os.path.join(globalVars.appArgs.configPath,'identificadorMusica-diagnostico')
        self.settings=os.path.join(globalVars.appArgs.configPath,'identificadorMusica.json')
        self.chromaprintDir=os.path.join(globalVars.appArgs.configPath,'identificadorMusica')
        self.fpcalc=os.path.join(self.chromaprintDir,'fpcalc.exe')
        if not globalVars.appArgs.secure:
            try: os.makedirs(self.chromaprintDir,exist_ok=True)
            except OSError: pass
            self.menu=gui.mainFrame.sysTrayIcon.toolsMenu
            self.submenu=wx.Menu()
            self.items=[]
            for label,handler in [(_('Configuração...'),self.configure),(_('Identificar ficheiro...'),self.chooseFile),(_('Metadados do Windows'),self.mediaInfo),(_('Repetir pesquisa...'),self.retry),(_('Abrir pasta do Chromaprint'),self.openChromaprint),(_('Abrir diagnóstico'),self.openDiagnostics),(_('Ajuda'),self.openHelp)]:
                item=self.submenu.Append(wx.ID_ANY,label)
                self.items.append(item)
                gui.mainFrame.sysTrayIcon.Bind(wx.EVT_MENU,handler,item)
            self.item=self.menu.AppendSubMenu(self.submenu,_('Identificador de música'))
    def openHelp(self,event):
        path=addonHandler.getCodeAddon().getDocFilePath()
        if path: os.startfile(path)
    def openChromaprint(self,event):
        try:
            os.makedirs(self.chromaprintDir,exist_ok=True)
            os.startfile(self.chromaprintDir)
        except OSError:
            ui.message(_('Não foi possível abrir a pasta do Chromaprint.'))
    def openDiagnostics(self,event):
        os.makedirs(self.diagnostics,exist_ok=True)
        os.startfile(self.diagnostics)
    def load(self):
        try:
            with open(self.settings,encoding='utf-8') as f: return json.load(f)
        except (OSError,ValueError): return {}
    def configure(self,event):
        s=self.load(); gui.mainFrame.prePopup()
        try:
            d=wx.Dialog(gui.mainFrame,title=_('Identificador de música'))
            try:
                box=wx.BoxSizer(wx.VERTICAL)
                box.Add(wx.StaticText(d,label=_('Chave API de aplicação AcoustID:')),0,wx.ALL,8)
                key=wx.TextCtrl(d,value=s.get('key',''),style=wx.TE_PASSWORD); box.Add(key,0,wx.EXPAND|wx.ALL,8)
                box.Add(wx.StaticText(d,label=_('Fonte de áudio:')),0,wx.ALL,8)
                source=wx.Choice(d,choices=[_('Áudio do sistema'),_('Microfone')]); source.SetName(_('Fonte de áudio')); source.SetSelection(1 if s.get('source')=='microphone' else 0); box.Add(source,0,wx.EXPAND|wx.ALL,8)
                box.Add(wx.StaticText(d,label=_('Dispositivo de entrada:')),0,wx.ALL,8)
                devices=[('',_('Microfone predefinido do Windows'))]
                try: devices.extend(microphones())
                except Exception: ui.message(_('Não foi possível enumerar os microfones.'))
                saved=s.get('device_id','')
                if saved and saved not in [x[0] for x in devices]: devices.append((saved,_('Microfone anteriormente selecionado (indisponível)')))
                mic=wx.Choice(d,choices=[x[1] for x in devices]); mic.SetName(_('Dispositivo de entrada')); mic.SetSelection(next((i for i,x in enumerate(devices) if x[0]==saved),0)); box.Add(mic,0,wx.EXPAND|wx.ALL,8)
                def updateSource(e=None): mic.Enable(source.GetSelection()==1)
                source.Bind(wx.EVT_CHOICE,updateSource); updateSource()
                box.Add(wx.StaticText(d,label=_('Serviço de identificação:')),0,wx.ALL,8)
                service=wx.Choice(d,choices=['Shazam','AudD','ACRCloud']); service.SetName(_('Serviço de identificação')); service.SetSelection(['Shazam','AudD','ACRCloud'].index(s.get('service')) if s.get('service') in ['Shazam','AudD','ACRCloud'] else 0); box.Add(service,0,wx.EXPAND|wx.ALL,8)
                box.Add(wx.StaticText(d,label=_('Duração da captação em segundos:')),0,wx.ALL,8)
                duration=wx.SpinCtrl(d,min=10,max=120,initial=int(s.get('duration',15))); box.Add(duration,0,wx.ALL,8)
                fallback=wx.CheckBox(d,label=_('Pesquisar automaticamente no outro serviço se não houver correspondências')); fallback.SetValue(s.get('fallback',True)); box.Add(fallback,0,wx.ALL,8)
                box.Add(wx.StaticText(d,label=_('Caminho do Python externo para Shazam (python.exe ou py):')),0,wx.ALL,8)
                python=wx.TextCtrl(d,value=s.get('python','py')); box.Add(python,0,wx.EXPAND|wx.ALL,8)
                extra={}
                for name,label,secret in [('user',_('Chave de utilizador AcoustID'),True),('audd',_('Token AudD'),True),('acr_host',_('Servidor ACRCloud'),False),('acr_key',_('Chave ACRCloud'),True),('acr_secret',_('Segredo ACRCloud'),True)]:
                    box.Add(wx.StaticText(d,label=label),0,wx.ALL,4)
                    field=wx.TextCtrl(d,value=s.get(name,''),style=wx.TE_PASSWORD if secret else 0); field.SetName(label); box.Add(field,0,wx.EXPAND|wx.ALL,4); extra[name]=field
                paid={}
                for name in ['AudD','ACRCloud']:
                    field=wx.CheckBox(d,label=_('Permitir pesquisa automática paga: ')+name); field.SetValue(s.get('auto_'+name,False)); box.Add(field,0,wx.ALL,4); paid[name]=field
                box.Add(d.CreateSeparatedButtonSizer(wx.OK|wx.CANCEL),0,wx.EXPAND|wx.ALL,8); d.SetSizerAndFit(box); key.SetFocus()
                if d.ShowModal()==wx.ID_OK:
                    s.pop('fpcalc',None)
                    with open(self.settings+'.tmp','w',encoding='utf-8') as f: json.dump({**s, **{k:v.GetValue().strip() for k,v in extra.items()}, **{'auto_'+k:v.GetValue() for k,v in paid.items()},'key':key.GetValue().strip(),'service':service.GetStringSelection(),'duration':duration.GetValue(),'python':python.GetValue().strip(),'fallback':fallback.GetValue(),'source':'microphone' if source.GetSelection()==1 else 'system','device_id':devices[mic.GetSelection()][0]},f)
                    os.replace(self.settings+'.tmp',self.settings); ui.message(_('Configuração guardada.'))
            finally: d.Destroy()
        except Exception as e: ui.message(_('Erro ao guardar a configuração: ')+str(e))
        finally: gui.mainFrame.postPopup()
    @scriptHandler.script(description=_('Identifica música através do áudio do sistema ou do microfone'),gesture='kb:NVDA+shift+m')
    def script_identificarMusica(self,gesture):
        self.start(False)
    def retry(self,event):
        if self.busy: ui.message(_('Identificação em curso.')); return
        gui.mainFrame.prePopup()
        try:
            with wx.SingleChoiceDialog(gui.mainFrame,_('Escolhe o serviço para pesquisar o áudio guardado.'),_('Repetir pesquisa'),['Shazam','AudD','ACRCloud']) as d:
                if d.ShowModal()!=wx.ID_OK: return
                service=d.GetStringSelection()
        finally:
            gui.mainFrame.postPopup()
        self.start(True,service)
    def start(self,reuse,service=None):
        if globalVars.appArgs.secure: return
        if self.busy: ui.message(_('Identificação em curso.')); return
        s=self.load(); key=s.get('key',''); service=service or s.get('service','Shazam'); service=service if service in ['Shazam','AudD','ACRCloud'] else 'Shazam'
        exe=self.fpcalc
        if service=='AcoustID' and not key: ui.message(_('Configura a chave API.')); return
        if service=='AcoustID' and not os.path.isfile(exe): ui.message(_('Instala o fpcalc.exe na pasta do Chromaprint. Consulta a ajuda do extra.')); return
        if reuse and not os.path.isfile(os.path.join(self.diagnostics,'audio.wav')): ui.message(_('Não existe áudio guardado.')); return
        duration=max(10,min(120,int(s.get('duration',15))))
        self.busy=True; self.cancel.clear(); ui.message(_('A pesquisar áudio guardado.') if reuse else _('A captar áudio durante {duration} segundos.').format(duration=duration)); tones.beep(440,100)
        threading.Thread(target=self.worker,args=(key,exe,duration,service,reuse,s.get('python') or 'py',s.get('fallback',True) and not reuse,s.get('source','system'),s.get('device_id',''),s),daemon=True).start()
    def worker(self,key,exe,duration,service,reuse,python,fallback,source,device_id,settings):
        msg=_('Identificação cancelada.'); matches=[]; report={}; path=os.path.join(self.diagnostics,'audio.wav')
        try:
            os.makedirs(self.diagnostics,exist_ok=True)
            for name in (() if reuse else ('audio.wav','diagnostico.json')):
                old=os.path.join(self.diagnostics,name)
                if os.path.exists(old): os.remove(old)
            if not reuse: capture(path,duration,self.cancel,source,device_id)
            if not reuse: report['source']=source
            if self.cancel.is_set(): return
            with wave.open(path,'rb') as f:
                rate=f.getframerate(); frames=f.getnframes(); raw=f.readframes(frames)
            samples=struct.iter_unpack('<h',raw)
            peak=0; squares=0
            for (v,) in samples:
                peak=max(peak,abs(v)); squares+=v*v
            rms=math.sqrt(squares/max(1,frames))
            report['audio']={'seconds':frames/rate,'sample_rate':rate,'peak':peak,'rms':rms}
            if peak<10 or rms<3: raise RuntimeError(_('O áudio captado contém silêncio ou volume demasiado baixo.'))
            report['service']=service
            report['attempts']=[]
            services=[service]
            if fallback: services.extend(x for x in ['Shazam','AudD','ACRCloud'] if x!=service and (x=='Shazam' or settings.get('auto_'+x,False)))
            for selected in services:
                if self.cancel.is_set(): return
                attempt={'service':selected}; report['attempts'].append(attempt)
                if selected=='AcoustID' and (not key or not os.path.isfile(exe)):
                    attempt['skipped']=_('AcoustID não configurado.')
                    msg=_('Não foi encontrada nenhuma música. AcoustID não configurado.')
                    continue
                try:
                    matches=self.lookup(selected,key,exe,python,path,frames,rate,attempt,settings)
                except Exception as e:
                    attempt['error']=services17.redact(str(e),settings)
                    msg=_('Erro na identificação: ')+attempt['error']
                    continue
                if matches:
                    msg=_('Música identificada por ')+selected+'.'
                    break
                msg=_('Não foi encontrada nenhuma música (')+', '.join(a['service'] for a in report['attempts'])+').'
        except Exception as e:
            msg=_('Erro na identificação: ')+services17.redact(str(e),settings); report['error']=msg
        finally:
            try:
                with open(os.path.join(self.diagnostics,'diagnostico.json'),'w',encoding='utf-8') as f: json.dump(services17.redactReport(report,settings),f,ensure_ascii=False,indent=2)
            except OSError: pass
            if not self.dead: wx.CallAfter(self.finish,msg,matches)
    def runExternal(self,command,timeout):
        with self.processLock:
            if self.dead or self.cancel.is_set(): raise RuntimeError(_('Identificação cancelada.'))
            p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
            self.process=p
        try:
            try: stdout,stderr=p.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                p.kill(); p.communicate(); raise
            return subprocess.CompletedProcess(command,p.returncode,stdout,stderr)
        finally:
            with self.processLock:
                if self.process is p: self.process=None
    def lookup(self,service,key,exe,python,path,frames,rate,report,settings):
        matches=[]
        wx.CallAfter(self.progress,service)
        if service in ('AudD','ACRCloud'):
            return services17.lookup(service,path,settings,report)
        if service=='Shazam':
            worker=os.path.join(os.path.dirname(__file__),'shazam-worker','shazam-worker.exe')
            command=[worker,path] if os.path.isfile(worker) else [python,os.path.join(os.path.dirname(__file__),'shazam_worker.py'),path]
            r=self.runExternal(command,120)
            if r.returncode: raise RuntimeError('Shazam: '+r.stderr.decode('utf-8','replace')[-2000:])
            result=json.loads(r.stdout); report['response']=result
            track=result.get('track') or {}
            if track.get('title'): matches.append((None,track['title'],track.get('subtitle','')))
            return matches
        r=self.runExternal([exe,'-json','-length','120',path],60)
        if r.returncode: raise RuntimeError(_('O Chromaprint não conseguiu analisar o áudio: ')+r.stderr.decode('utf-8','replace'))
        fp=json.loads(r.stdout)
        report['chromaprint']={'duration':fp['duration'],'fingerprint_length':len(fp['fingerprint'])}
        params={'duration':round(fp['duration']),'fingerprint':fp['fingerprint'],'meta':'recordings'}
        headers={'Acoustid-App-Key':key,'User-Agent':'identificadorMusica/2.0','Content-Type':'application/x-www-form-urlencoded'}
        if settings.get('user'): headers['Acoustid-User-Key']=settings['user']
        data=urllib.parse.urlencode(params).encode()
        req=urllib.request.Request('https://api.acoustid.org/v2/lookup',data=data,headers=headers)
        try:
            with urllib.request.urlopen(req,timeout=25) as response:
                report['http_status']=response.status; body=response.read().decode('utf-8','replace')
        except urllib.error.HTTPError as e:
            report['http_status']=e.code; body=e.read().decode('utf-8','replace'); report['response']=services17.redact(body,settings)
            try:
                error=json.loads(body).get('error',{}); detail=error.get('message','')
                if error.get('code')==21: detail=_('Configura a chave de utilizador AcoustID.')
            except ValueError: detail=''
            raise RuntimeError('HTTP '+str(e.code)+': '+services17.redact(detail,settings))
        report['response']=services17.redact(body,settings); result=json.loads(body)
        if result.get('status')!='ok': raise RuntimeError('AcoustID: '+result.get('error',{}).get('message',_('pedido rejeitado')))
        return services17.rank(result,fp['duration'])
    def chooseFile(self,event=None):
        if self.busy or globalVars.appArgs.secure: return
        gui.mainFrame.prePopup()
        try:
            with wx.FileDialog(gui.mainFrame,_('Selecionar ficheiro musical'),wildcard=_('Áudio (*.mp3;*.wav;*.flac;*.m4a;*.ogg;*.wma)')+'|*.mp3;*.wav;*.flac;*.m4a;*.ogg;*.wma|*.*|*.*',style=wx.FD_OPEN|wx.FD_FILE_MUST_EXIST) as d:
                if d.ShowModal()!=wx.ID_OK: return
                path=d.GetPath()
        finally:
            gui.mainFrame.postPopup()
        self.fileService(path)
    @scriptHandler.script(description=_('Identificar ficheiro selecionado no Explorador'),gesture='kb:NVDA+shift+alt+m')
    def script_file(self,gesture):
        if self.busy or globalVars.appArgs.secure: return
        try:
            import api
            obj=api.getFocusObject()
            if obj.appModule.appName.lower()!='explorer': raise ValueError()
            import comtypes.client
            shell=comtypes.client.CreateObject('Shell.Application',dynamic=True)
            import ctypes
            hwnd=ctypes.windll.user32.GetForegroundWindow()
            paths=[w.Document.SelectedItems().Item(0).Path for w in shell.Windows() if int(w.HWND)==hwnd and w.Document.SelectedItems().Count==1]
            if len(paths)!=1 or not os.path.isfile(paths[0]): raise ValueError()
        except Exception:
            wx.CallAfter(self.chooseFile); return
        wx.CallAfter(self.fileService, paths[0])
    def fileService(self,path):
        gui.mainFrame.prePopup()
        try:
            with wx.SingleChoiceDialog(gui.mainFrame,_('Serviço para identificar o ficheiro'),_('Identificar ficheiro'),['AcoustID','Shazam']) as d:
                if d.ShowModal()!=wx.ID_OK: return
                service=d.GetStringSelection()
        finally:
            gui.mainFrame.postPopup()
        s=self.load(); exe=self.fpcalc
        if service=='AcoustID' and not os.path.isfile(exe):
            ui.message(_('Instala o fpcalc.exe na pasta do Chromaprint. Consulta a ajuda do extra.')); return
        if service=='AcoustID' and not s.get('key'):
            ui.message(_('Configura a chave API de aplicação AcoustID.')); return
        if service=='AcoustID' and datetime.date.today()>=datetime.date(2027,1,1) and not s.get('user'):
            ui.message(_('Configura a chave de utilizador AcoustID.')); return
        self.busy=True; self.cancel.clear()
        threading.Thread(target=self.fileWorker,args=(path,service,s,exe),daemon=True).start()
    def fileWorker(self,path,service,s,exe):
        report={'service':service,'source':'file'}; matches=[]
        try:
            matches=self.lookup(service,s.get('key',''),exe,s.get('python') or 'py',path,0,1,report,s)
            msg=_('Música identificada por ')+service if matches else _('Não foi encontrada nenhuma música.')
        except Exception as e:
            msg=services17.redact(str(e),s); report['error']=msg
        finally:
            try:
                os.makedirs(self.diagnostics,exist_ok=True)
                with open(os.path.join(self.diagnostics,'diagnostico-ficheiro.json'),'w',encoding='utf-8') as f: json.dump(services17.redactReport(report,s),f,ensure_ascii=False,indent=2)
            except OSError: pass
            if not self.dead: wx.CallAfter(self.finish,msg,matches)
    def mediaInfo(self,event=None):
        if self.busy or globalVars.appArgs.secure: return
        self.busy=True
        def run():
            try:
                title,artist=services17.media()
                msg=_('Metadados do Windows'); matches=[(None,title,artist)]
            except Exception as e: msg=str(e); matches=[]
            if not self.dead: wx.CallAfter(self.finish,msg,matches)
        threading.Thread(target=run,daemon=True).start()
    def showResults(self,msg,matches):
        gui.mainFrame.prePopup()
        try:
            d=wx.Dialog(gui.mainFrame,title=_('Resultado da identificação'))
            try:
                box=wx.BoxSizer(wx.VERTICAL)
                label=wx.StaticText(d,label=_('Correspondências encontradas:')); box.Add(label,0,wx.ALL,8)
                content=msg+'\r\n\r\n'+'\r\n\r\n'.join((_('Música: ')+title+_('\r\nIntérprete: ')+(artist or _('Desconhecido'))+_('\r\nCorrespondência: ')+(format(score*100,'.1f')+'%' if score is not None else _('Não indicada pelo serviço'))) for score,title,artist in matches)
                field=wx.TextCtrl(d,value=content,style=wx.TE_MULTILINE|wx.TE_READONLY,size=(520,240)); field.SetName(_('Correspondências encontradas')); box.Add(field,1,wx.EXPAND|wx.ALL,8)
                copy=wx.Button(d,label=_('Copiar informação')); box.Add(copy,0,wx.ALL,8)
                def doCopy(event):
                    if wx.TheClipboard.Open():
                        try: wx.TheClipboard.SetData(wx.TextDataObject(content))
                        finally: wx.TheClipboard.Close()
                        ui.message(_('Informação copiada.'))
                copy.Bind(wx.EVT_BUTTON,doCopy)
                close=wx.Button(d,wx.ID_CANCEL,label=_('Fechar')); box.Add(close,0,wx.ALL,8)
                d.SetSizerAndFit(box); field.SetFocus(); field.SetInsertionPoint(0); d.ShowModal()
            finally: d.Destroy()
        finally: gui.mainFrame.postPopup()
    def progress(self,service):
        if not self.dead:
            tones.beep(550,100); ui.message(_('A consultar {service}.').format(service=service))
            if self.signalTimer is None:
                self.signalTimer=wx.CallLater(3000,self.processingSignal)
    def processingSignal(self):
        self.signalTimer=None
        if self.busy and not self.dead:
            tones.beep(550,70)
            self.signalTimer=wx.CallLater(3000,self.processingSignal)
    def finish(self,msg,matches):
        if not self.dead:
            self.busy=False
            if self.signalTimer is not None: self.signalTimer.Stop(); self.signalTimer=None
            tones.beep(880,100); ui.message(msg)
            self.showResults(msg,matches)
    def terminate(self):
        self.dead=True; self.cancel.set()
        with self.processLock:
            p=self.process
            if p is not None and p.poll() is None:
                try:
                    p.kill(); p.wait(timeout=5)
                except (OSError,subprocess.TimeoutExpired): pass
        if self.signalTimer is not None: self.signalTimer.Stop(); self.signalTimer=None
        if self.item is not None:
            for item in self.items:
                gui.mainFrame.sysTrayIcon.Unbind(wx.EVT_MENU,id=item.GetId())
            self.menu.DestroyItem(self.item)
        super().terminate()

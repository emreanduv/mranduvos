import subprocess as sp, tempfile, os, json, zipfile, io
from pathlib import Path
from unittest.mock import patch
os.chdir(Path(__file__).resolve().parents[2] / 'paketler/mranduvos-karsilama/usr/lib/mranduvos')
def module(n):
 d={'__name__':'test'}
 exec(compile(Path(n).read_text(),n,'exec'),d)
 return d
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)
 os.environ['HOME']=tmp
 m=module('cm0102-kur')
 Path(m['CD']).mkdir(parents=True)
 old=Path(m['CD'])/'old'
 old.touch()
 for name in ['../x','/tmp/x','x\\y','bad.zip','CD/SETUP.EXE']:
  z=str(t/'cd.zip')
  with zipfile.ZipFile(z,'w') as a:a.writestr(name,'sample')
  try: assert Path(m['kalip_ac'](z)).read_text()=='sample' and name.startswith('CD/')
  except SystemExit:assert old.exists() and not name.startswith('CD/')
 m['kisayol_yaz']('x')
 assert 'Exec=/usr/lib/mranduvos/cm0102-kur' in Path(m['KISAYOL']).read_text()
 u=module('uzak-erisim')
 u['ISARET']=str(t/'state')
 name='rustdesk-1.4.0-x86_64.deb'
 url='https://github.com/rustdesk/rustdesk/releases/download/1.4.0/'+name
 u['mimari']=lambda:'x86_64'
 for addr,digest in [(url,None),(url,'sha256:bad'),(url+'/extra','sha256:'+'0'*64),(url,'sha256:'+'0'*64)]:
  data=json.dumps(dict(tag_name='1.4.0',assets=[dict(name=name,browser_download_url=addr,digest=digest)]))
  def curl(cmd,**kw):
   assert cmd[0]=='curl' and addr==url and len(digest or '')==71
   Path(cmd[-2]).write_bytes(b'bad')
   return sp.CompletedProcess(cmd,0)
  with patch('urllib.request.urlopen',return_value=io.StringIO(data)),patch('subprocess.run',curl):
   try:u['rustdesk_kur']();assert False
   except SystemExit:pass
 calls=[]
 def run(cmd,**kw):
  calls.append(cmd)
  out='install ok installed' if cmd[0]=='dpkg-query' else 'masked' if cmd[-1]=='sleep.target' else 'loaded'
  if cmd[1] in ('mask','unmask'): assert 'sleep.target' not in cmd and len(cmd)==6
  return sp.CompletedProcess(cmd,0,stdout=out)
 with patch('subprocess.run',run):
  u['ac']();u['ac']();u['kapat']();n=len(calls);u['kapat']();assert len(calls)==n
  def fail(cmd,**kw):
   if cmd[1]=='mask':raise sp.CalledProcessError(1,cmd)
   return run(cmd,**kw)
  with patch('subprocess.run',fail):
   try:u['ac']();assert False
   except sp.CalledProcessError:assert not Path(u['ISARET']).exists()
 for name,body in [('lspci','printf "%s" "$PCI_INPUT"'),('apt-get','echo "$@"'),('flatpak','echo "$@" >> "$LOG"; case "$*" in *--show-runtime*) echo org.freedesktop.Platform/x86_64/25.08;; *Gstreamer*) exit "$FAIL";; esac')]:
  p=t/name;p.write_text('#!/bin/sh\n'+body);p.chmod(0o755)
 env=dict(os.environ,PATH=tmp+':/usr/bin:/bin',LOG=str(t/'log'))
 for vendor,arg,expect in [('1002',[],False),('8086',[],False),('8086',['--nvidia'],True),('1002',[],True)]:
  pci='0000:01:00.0 0302: 10de:1111\n0000:00:02.0 '+('0403' if expect and not arg else '0300')+': '+vendor+':abcd\n'
  s=sp.check_output(['sh','surucu-kur',*arg],env=dict(env,PCI_INPUT=pci),text=True)
  assert ('nvidia-driver' in s)==expect
 for fail in (0,1):
  r=sp.run(['sh','yayin-paketi'],env=dict(env,FAIL=str(fail)),capture_output=True,text=True)
  assert r.returncode==fail and ('paketi kuruldu' in r.stdout)==(not fail)
  assert 'OBSVkCapture//25.08' in (t/'log').read_text()
print('OK')

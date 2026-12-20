"""Refresh the chapter packs and embedded opening after changing files in assets/."""
import json, hashlib, base64
from pathlib import Path

root = out = Path(__file__).resolve().parent
s=(root/'index.html').read_text(encoding='utf-8')
d=json.loads(s.split('const D=')[1].split(', N=D.nodes')[0])
paths=['assets/'+k for k in ['B07.webp','V033.mp3','S09.mp3','S03.mp3','M07.mp3']]
index={};packs={}
def pack(files):
 raw=bytearray();entries={}
 for path in files:
  b=(root/path).read_bytes()
  entries[path]=[len(raw),len(b)];raw+=b
 name='gj-'+hashlib.sha256(raw).hexdigest()[:12]+'.bin'
 packs[name]=raw
 for p,location in entries.items():index[p]=[name,*location]
pack(paths)
rest=[]
for x in d['cues']:
 paths=[d['images'][i] for i in [x['background'],*x['portraits'],*x.get('slides',[])]]
 paths+=['assets/'+x[k]+'.mp3' for k in ('voice','se','music','afterVoice') if x.get(k)]
 if x['id']=='L426':paths+=['assets/06-posters.webp']
 if x['background']=='B01':paths+=['assets/B02.webp','assets/B08.webp']
 for p in paths:
  if p not in index and p not in rest:rest.append(p)
for f in sorted((root/'assets').glob('*')):
 p='assets/'+f.name
 if p not in index and p not in rest:rest.append(p)
group=[];n=0
for p in rest:
 size=(root/p).stat().st_size
 if n+size>1300000 and n>360000:pack(group);group=[];n=0
 group.append(p);n+=size
if group:pack(group)
print(len(index),len(packs),[len(b) for b in packs.values()])
for path,(name,start,size) in index.items():assert packs[name][start:start+size]==(root/path).read_bytes()
for name, data in list(packs.items())[1:]:
    (out/name).write_bytes(data)

def replace_region(source, left, right, value):
    start = source.index(left)
    end = source.index(right, start)
    return source[:start]+value+source[end:]

sizes = {k:len(v) for k,v in packs.items()}
s = replace_region(s, 'const packIndex=', ';\nconst mime=',
                   'const packIndex='+json.dumps(index)+', packSizes='+json.dumps(sizes))
name, opening = next(iter(packs.items()))
encoded = base64.b64encode(opening).decode('ascii')
s = replace_region(s, 'inlineMedia("', '\nconst http=',
                   f'inlineMedia("{name}","{encoded}");')
(out/'index.html').write_bytes(s.encode('utf-8'))

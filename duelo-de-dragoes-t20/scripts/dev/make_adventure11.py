"""Monta o documento Adventure da aventura 11 a partir de actors11.json (gerado pelo ambiente do parser)."""
import json, glob, copy, random, string, re, unicodedata, sys
from pathlib import Path
rnd=random.Random(1111); alpha=string.ascii_letters+string.digits
def nid(): return ''.join(rnd.choice(alpha) for _ in range(16))
SRC=Path('packs-src/duelo-de-dragoes')
adv=json.load(open(glob.glob(str(SRC/'10-castelo-escarlate_*.json'))[0],encoding='utf-8'))
pf=json.load(open(glob.glob(str(SRC/'pasta-aventura-10_*.json'))[0],encoding='utf-8'))
actors=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/tmp/sbh/actors11.json',encoding='utf-8'))
MOD='modules/duelo-de-dragoes-t20/assets/aventura-11'
STATS={"coreVersion":"14.370","systemId":"tormenta20","systemVersion":"1.6.7","createdTime":None,"modifiedTime":None,"lastModifiedBy":None,"compendiumSource":None,"duplicateSource":None,"exportSource":None}
def norm_item(i):
    i['_id']=i.get('_id') if i.get('_id') not in (None,'tmp') else nid()
    i['folder']=None; i['ownership']={'default':0}; i.setdefault('flags',{}); i['_stats']=copy.deepcopy(STATS)
    for k in ('uuid','_key'): i.pop(k,None)
    for e in i.get('effects',[]) or []:
        if not e.get('_id'): e['_id']=nid()
        e.pop('_key',None); e['_stats']=copy.deepcopy(STATS)
pid=nid(); pf11=copy.deepcopy(pf); pf11.update({'_id':pid,'_key':f'!folders!{pid}','name':'Aventura 11','sort':0}); pf11['_stats']=copy.deepcopy(STATS)
for old in SRC.glob('pasta-aventura-11_*.json'): old.unlink()
for old in SRC.glob('11-bruma-ardente_*.json'): old.unlink()
(SRC/f'pasta-aventura-11_{pid}.json').write_text(json.dumps(pf11,ensure_ascii=False,indent=2),encoding='utf-8')
ftpl=copy.deepcopy(adv['folders'][0]); folders=[]; fid={}
for typ in ('Actor','Scene','JournalEntry'):
    root=copy.deepcopy(ftpl); root.update({'_id':nid(),'type':typ,'folder':None,'name':'Duelo de Dragões','sort':0,'color':'#6b0606'}); root['_stats']=copy.deepcopy(STATS)
    kid=copy.deepcopy(ftpl); kid.update({'_id':nid(),'type':typ,'folder':root['_id'],'name':'11 - Bruma Ardente','sort':100000,'color':'#c01c28'}); kid['_stats']=copy.deepcopy(STATS)
    folders+=[root,kid]; fid[typ]=kid['_id']
for a in actors:
    a['folder']=fid['Actor']; a['_stats']=copy.deepcopy(STATS); a['_id']=a.get('_id') or nid()
    for i in a['items']: norm_item(i)
grid={'acampamento':(81.5,178.5),'masmorra':(57.5,180.0),'templo':(76.5,182.5)}
scenes=[]
for i,(nome,(ox,oy)) in enumerate(grid.items()):
    scenes.append({"_id":nid(),"name":nome.capitalize(),"active":False,"navigation":True,"navOrder":i,"navName":"",
      "background":{"src":f"{MOD}/mapas/{nome}.webp","anchorX":0,"anchorY":0,"offsetX":0,"offsetY":0,"fit":"fill","scaleX":1,"scaleY":1,"rotation":0,"tint":"#ffffff","alphaThreshold":0},
      "foreground":None,"foregroundElevation":None,"thumb":None,"width":2539,"height":3366,"padding":0,"initial":{"x":None,"y":None,"scale":None},
      "backgroundColor":"#999999","grid":{"type":1,"size":300,"style":"solidLines","thickness":1,"color":"#000000","alpha":0,"distance":1.5,"units":"m"},
      "shiftX":round(ox%300),"shiftY":round(oy%300),"tokenVision":True,"fog":{"exploration":True,"overlay":None,"colors":{"explored":None,"unexplored":None}},
      "environment":{},"drawings":[],"tokens":[],"lights":[],"notes":[],"sounds":[],"regions":[],"templates":[],"tiles":[],"walls":[],
      "playlist":None,"playlistSound":None,"journal":None,"journalEntryPage":None,"weather":"","folder":fid['Scene'],"sort":(i+1)*100000,
      "ownership":{"default":0},"flags":{},"_stats":copy.deepcopy(STATS)})
def journal(nome,slugname,i):
    return {"_id":nid(),"name":nome,"pages":[{"_id":nid(),"name":nome,"type":"image","title":{"show":True,"level":1},"image":{"caption":""},"text":{"format":1},"video":{"controls":True,"volume":0.5},"src":f"{MOD}/handouts/{slugname}.webp","system":{},"sort":0,"ownership":{"default":-1},"flags":{},"_stats":copy.deepcopy(STATS)}],
      "folder":fid['JournalEntry'],"sort":(i+1)*100000,"ownership":{"default":0},"flags":{},"_stats":copy.deepcopy(STATS)}
journals=[journal(n,s,i) for i,(n,s) in enumerate([('Ginete de Serpe','ginete-de-serpe'),('Katar','katar'),('Rebelde da Bruma','rebelde-da-bruma'),('Trishantyr','trishantyr')])]
aid=nid(); doc=copy.deepcopy(adv)
doc.update({'_id':aid,'_key':f'!adventures!{aid}','name':'Bruma Ardente','img':None,'caption':'','description':'','folder':pid,'sort':0,
  'actors':actors,'scenes':scenes,'journal':journals,'items':[],'tables':[],'macros':[],'cards':[],'playlists':[],'combats':[],'folders':folders})
doc['_stats']=copy.deepcopy(STATS)
out=SRC/f'11-bruma-ardente_{aid}.json'; out.write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
ids=[]
for a in actors:
    ids.append(a['_id']); ids+=[i['_id'] for i in a['items']]; ids+=[e['_id'] for i in a['items'] for e in (i.get('effects') or [])]
ids+=[s['_id'] for s in scenes]+[j['_id'] for j in journals]+[f['_id'] for f in folders]
print('gravado',out.name,f'({out.stat().st_size//1024} KB) | atores',len(actors),'| itens',sum(len(a["items"]) for a in actors),'| cenas',len(scenes),'| diários',len(journals),'| ids duplicados:',len(ids)-len(set(ids)))

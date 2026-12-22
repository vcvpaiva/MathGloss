"""Run Lucy's two loaders unchanged against an in-memory store that applies their MERGE statements."""
import sys,types,collections,json
from pathlib import Path
R=Path(sys.argv[1] if len(sys.argv)>1 else '.')  # path to a copy of MathGloss
class Store:
    def __init__(s): s.nodes=collections.defaultdict(dict); s.rels=collections.defaultdict(set)
    def run(s,q,**k):
        if 'sources' in k:
            for x in k['sources']: s.nodes['Source'].setdefault(x['id'],x)
        elif 'rows' in k:
            for r in k['rows']:
                if r['source_id'] not in s.nodes['Source']: continue
                s.nodes['Concept'].setdefault(r['concept_id'],{'label':r['concept_label']})
                s.nodes['Mention'].setdefault(r['mention_id'],r)
                s.rels['HAS_MENTION'].add((r['concept_id'],r['mention_id'],r['source_id']))
                s.rels['FROM_SOURCE'].add((r['mention_id'],r['source_id']))
        elif 'batch' in k:
            create='MERGE (src:Concept' in q
            for r in k['batch']:
                for a in('source','target'):
                    if create: s.nodes['Concept'].setdefault(r[a+'_id'],{'label':r[a+'_label'],'added_by':r['source_name']})
                if not create and not(r['source_id'] in s.nodes['Concept'] and r['target_id'] in s.nodes['Concept']): continue
                s.nodes['Assertion'].setdefault(r['assertion_id'],r)
                s.rels['SUBJECT'].add((r['assertion_id'],r['source_id'])); s.rels['OBJECT'].add((r['assertion_id'],r['target_id']))
        elif 'id' in k: s.nodes['Source'].setdefault(k['id'],k)
        else: raise SystemExit('unknown query '+q)
class Sess:
    def __init__(s,st): s.st=st
    def __enter__(s): return s
    def __exit__(s,*a): pass
    def execute_write(s,f): f(s.st)
class Drv:
    def __init__(s,st): s.st=st
    def session(s,**k): return Sess(s.st)
    def close(s): pass
cur=None
m=types.ModuleType('neo4j')
class GraphDatabase:
    @staticmethod
    def driver(*a,**k): return Drv(cur)
m.GraphDatabase=GraphDatabase; sys.modules['neo4j']=m
sys.path.insert(0,str(R/'scripts/graphing'))
import load_mentions_to_neo4j as LM, load_relations_to_neo4j as LR
import io,contextlib
D=R/'data/relations'
SETS=[('graph_edges.csv','wikidata','Wikidata'),('mathlib_extends_edges.csv','mathlib','Mathlib'),('chicago_llm_relations.csv','chicago_llm','Chicago LLM'),('nlab_llm_relations.csv','nlab_llm','nLab LLM')]
def build(existing):
    global cur; cur=Store()
    with contextlib.redirect_stdout(io.StringIO()):
        LM.main(['--input',str(R/'data/database.csv'),'--password','x'])
        for f,i,n in SETS:
            a=['--input',str(D/f),'--password','x','--source-id',i,'--source-name',n,'--no-progress']
            if existing: a+=['--match-existing']
            LR.main(a)
    return cur
if __name__=='__main__':
    for ex in (False,True):
        g=build(ex); print('\n#### match-existing' if ex else '\n#### default (creates concepts)')
        for k,v in g.nodes.items(): print(k,len(v))
        print('nodes',sum(map(len,g.nodes.values())))
        for k,v in g.rels.items(): print(k,len(v))
        print('edges',sum(map(len,g.rels.values())))
        C=collections.Counter(a['source_name'] for a in g.nodes['Assertion'].values()); print('assertions by origin',dict(C))
        P=collections.Counter(a['pred'] for a in g.nodes['Assertion'].values()); print('preds',len(P),P.most_common(12))
        print('mentions by source',collections.Counter(x['source_id'] for x in g.nodes['Mention'].values()))
        used={x for r in('SUBJECT','OBJECT') for _,x in g.rels[r]}; print('concepts in an assertion',len(used),'isolated',len(g.nodes['Concept'])-len(used))
        print('added concepts',collections.Counter(c.get('added_by') for c in g.nodes['Concept'].values()), 'without Q-id',sum(1 for c in g.nodes['Concept'] if not c.startswith('Q')))
        pairs=collections.defaultdict(set)
        for a in g.nodes['Assertion'].values(): pairs[a['source_id'],a['target_id']].add(a['source_name'])
        print('pairs',len(pairs),'claimed by >1 origin',sum(len(v)>1 for v in pairs.values()))

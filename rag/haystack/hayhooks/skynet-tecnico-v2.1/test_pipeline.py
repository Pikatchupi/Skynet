import sys
import types
import unittest
from dataclasses import dataclass
from unittest.mock import Mock

# Isolate external runtime. No network, installed Haystack or laboratory access.
h = types.ModuleType('hayhooks')
h.BasePipelineWrapper = object
h.streaming_generator = Mock()
sys.modules['hayhooks'] = h
import pipeline_wrapper as p

CAT = {'oracle-db': {'19c','12.2'}, 'postgresql':{'18.7'}, 'solaris':{'11.3'}}
def plan(q, previous=None):
    hist = ([{'role':'user','content':previous},{'role':'assistant','content':'Respuesta anterior'}] if previous else [])
    return p.interpret(hist+[{'role':'user','content':q}], CAT)

@dataclass
class Doc:
    id: str
    content: str
    meta: dict

def doc(id, text, page=1):
    return Doc(id,text,{'file_name':'manual.pdf','page_number':page,'product':'oracle-db','version':'19c'})

class Tests(unittest.TestCase):
    def test_general(self): self.assertIsNone(plan('¿Qué es ZFS?')['filters'])
    def test_product(self): self.assertEqual(plan('PostgreSQL ¿qué es MVCC?')['filters'],p.condition('product','postgresql'))
    def test_version(self): self.assertIn(p.condition('version','19c'),plan('Oracle 19c ORA-01552')['filters']['conditions'])
    def test_unknown_version(self): self.assertTrue(plan('Oracle 23c ORA-01552')['blocked'])
    def test_compare_unknown(self): self.assertIsNone(plan('Diferencias entre ZFS y LVM')['filters'])
    def test_compare_known(self): self.assertEqual(plan('Diferencias entre Oracle 19c y PostgreSQL 18.7')['filters']['operator'],'OR')
    def test_follow(self):
        x=plan('¿Cómo puedo diagnosticarlo?','Oracle 19c ORA-01552')
        self.assertIn('ORA-01552',x['anchors']); self.assertEqual(x['question'],'¿Cómo puedo diagnosticarlo?'); self.assertIn(p.condition('version','19c'),x['filters']['conditions'])
    def test_change(self):
        x=plan('¿Cómo hago una tortilla?','Oracle 19c ORA-01552'); self.assertIsNone(x['filters']); self.assertFalse(x['anchors'])
    def test_punctuation(self):
        self.assertEqual(p.anchors('ORA-04031. V$ROLLSTAT, UNDO_RETENTION.'),['ORA-04031','V$ROLLSTAT','UNDO_RETENTION'])
        self.assertTrue(p.literal('ORA-04031.', 'ORA-04031')); self.assertFalse(p.literal('ORA-040311','ORA-04031')); self.assertFalse(p.literal('V$ROLLSTAT_EXT','V$ROLLSTAT'))
    def test_strict(self): self.assertTrue(plan('Solo documentación local')['strict'])
    def test_query(self):
        x=p.custom_query(None,'ORA-01552')['query']['bool']; self.assertNotIn('filter',x); self.assertEqual(x['must'],[{'term':{'content.technical':'ora-01552'}}])
    def test_retrieval(self):
        d=doc('exact','ORA-01552 cause'); e=doc('other','undo segments',2); noise=doc('noise','ORA-015521')
        bm=Mock(); bm.run.side_effect=[{'documents':[noise,d]},{'documents':[e]}]
        vec=Mock(); vec.run.return_value={'documents':[e]}; emb=Mock(); emb.run.return_value={'embedding':[0.1]}; join=Mock(); join.run.return_value={'documents':[e,e]}; win=Mock(); win.run.side_effect=lambda **k:{'context_windows':[k['retrieved_documents'][0].content]}
        x=plan('Oracle 19c ORA-01552'); c,m,ids=p.retrieve(x,bm,vec,emb,join,win)
        self.assertEqual(ids,['exact']); self.assertFalse(m); self.assertEqual([i['id'] for i in c],['exact','other']); self.assertEqual(win.run.call_count,2)
        self.assertEqual(vec.run.call_args.kwargs['filters'],x['filters']); self.assertEqual(bm.run.call_args.kwargs['filters'],x['filters']); self.assertEqual(join.run.call_args.kwargs['top_k'],6); emb.run.assert_called_once()
    def test_missing_exact(self):
        bm=Mock(); bm.run.return_value={'documents':[]}; vec=Mock(); vec.run.return_value={'documents':[]}; emb=Mock(); emb.run.return_value={'embedding':[0.1]}; join=Mock(); join.run.return_value={'documents':[]}; win=Mock()
        c,m,ids=p.retrieve(plan('ORA-99999'),bm,vec,emb,join,win); self.assertEqual(m,['ORA-99999']); self.assertFalse(c)
    def test_catalog(self):
        store=Mock(); store.get_metadata_field_unique_values.side_effect=[(['oracle-db'],1),(['19c'],1)]; self.assertEqual(p.discover_catalog(store),{'oracle-db':{'19c'}})
    def test_pages(self):
        c=[{'label':f'D{i}','id':str(i),'meta':{'file_name':'a','page_number':i},'text':'same'} for i in (1,2)]
        text,used=p.evidence_text(c); self.assertEqual(len(used),2); self.assertIn('ancla: 2',text)
    def test_error_stream(self):
        w=p.PipelineWrapper(); import threading,time; w.lock=threading.Lock(); w.pipeline=object(); h.streaming_generator.side_effect=RuntimeError('test'); self.assertIn('Error de generación',''.join(w._stream([], 'test',time.monotonic()))); h.streaming_generator.side_effect=None

if __name__=='__main__': unittest.main(verbosity=2)

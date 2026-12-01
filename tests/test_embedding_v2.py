"""Offline v2 contract tests: no weights, inference runtime construction or sockets."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from uuid import UUID
import numpy as np
import pytest
from pydantic import ValidationError
from test_inference_service import FakeRuntime,client,payload,IDENTITY,TOKEN
from src.inference_contracts import EmbeddingV2,text_hash
from src.inference_runtime import Runtime

class ObservedRuntime(FakeRuntime):
    calls=0
    def embed_observed(self,text):
        self.calls+=1
        return self.embed(text),dict(content_sha256=text_hash(text),input_utf8_bytes=len(text.encode('utf-8')),
            token_count=3,token_ids_sha256=hashlib.sha256(b'[101,100,102]').hexdigest())

def test_v1_exact_keys_and_v2_repeated_execution():
    rt=ObservedRuntime();body=payload('Cafe\u0301 \U0001f600')
    with client(rt) as c:
        old=c.post('/v1/embeddings',json=body)
        assert set(old.json())=={'schema_version','experimental','request_id','content_sha256','encoder','dimension','vector'}
        first=c.post('/v2/embeddings',json=body);second=c.post('/v2/embeddings',json=body)
        assert first.status_code==second.status_code==200
        a=EmbeddingV2.model_validate_json(first.content);b=EmbeddingV2.model_validate_json(second.content)
        assert a.execution.id!=b.execution.id and a.execution.id!=UUID(body['request_id'])
        assert a.content_sha256==text_hash(body['text']) and a.input_utf8_bytes==len(body['text'].encode('utf-8'))
        assert a.encoder.model_dump()==IDENTITY and a.dimension==384 and a.encoder.normalized
        assert not a.truncated and a.execution.device=='cpu' and rt.calls==2

@pytest.mark.parametrize('change',[{'execution':{'id':'00000000-0000-0000-0000-000000000000'}},
    {'schema_version':'v2'},{'vector':[1.]}, {'content_sha256':'0'*64}, {'text':'x'*16001}])
def test_caller_forgery_and_limits(change):
    rt=ObservedRuntime()
    with client(rt) as c:assert c.post('/v2/embeddings',json={**payload(),**change}).status_code==422
    assert rt.calls==0

def test_batch_and_versions_unsupported():
    with client(ObservedRuntime()) as c:
        assert c.post('/v2/embeddings',json=[payload(),payload()]).status_code==422
        assert c.post('/v3/embeddings',json=payload()).status_code==404
        assert c.post('/v2/embeddings',content=b'x'*131073,headers={'Content-Type':'application/json'}).status_code==413

@pytest.mark.parametrize('kind',['missing','wrong','origin','host','query'])
def test_v2_boundaries(kind):
    rt=ObservedRuntime()
    with client(rt) as c:
        headers={};url='/v2/embeddings'
        if kind=='missing':c.headers.pop('X-API-Key')
        if kind=='wrong':headers['X-API-Key']='wrong'
        if kind=='origin':headers['Origin']='http://evil.example'
        if kind=='host':headers['Host']='evil.example'
        if kind=='query':url+='?extra=1'
        assert c.post(url,json=payload(),headers=headers).status_code in (401,403)
    assert rt.calls==0

@pytest.mark.parametrize('value',[[0.]*384,[1.]*383,[float('nan')]+[0.]*383,[float('inf')]+[0.]*383,[2.]+[0.]*383])
def test_invalid_vectors_fail_without_receipt(value):
    rt=ObservedRuntime();rt.embed=lambda text:np.array(value)
    with client(rt) as c:
        response=c.post('/v2/embeddings',json=payload())
        assert response.status_code==503 and 'execution' not in response.json()

def test_provider_failure_and_bad_observed_input():
    rt=ObservedRuntime()
    def fail(text):raise ValueError('synthetic failure')
    rt.embed_observed=fail
    with client(rt) as c:assert c.post('/v2/embeddings',json=payload()).status_code==503
    rt=ObservedRuntime();original=rt.embed_observed
    def mismatch(text):
        vector,observed=original(text);observed['content_sha256']='0'*64
        return vector,observed
    rt.embed_observed=mismatch
    with client(rt) as c:assert c.post('/v2/embeddings',json=payload()).status_code==503

class Tokens:
    do_lower_case=True
    def tokenizer(self,texts,**kwargs):
        assert kwargs==dict(padding=False,truncation=False,add_special_tokens=True)
        assert texts==['synthetic']
        return {'input_ids':[[101,100,102]]}

class Encoder:
    max_seq_length=256
    def __getitem__(self,key):return Tokens()
    def tokenize(self,texts):return {'input_ids':np.array([[101,100,102]])}

def test_runtime_observed_path_without_model():
    rt=object.__new__(Runtime);rt.encoder=Encoder();rt.embed=lambda text:np.array([1.]+[0.]*383)
    vector,observed=rt.embed_observed(' Synthetic ')
    assert observed['token_count']==3 and observed['content_sha256']==text_hash(' Synthetic ')
    assert observed['token_ids_sha256']==hashlib.sha256(b'[101,100,102]').hexdigest()
    assert observed['input_utf8_bytes']==11

def test_overflow_rejected_before_encode():
    class Long(Tokens):
        def tokenizer(self,*args,**kwargs):return {'input_ids':[[101]*257]}
    class LongEncoder(Encoder):
        def __getitem__(self,key):return Long()
    rt=object.__new__(Runtime);rt.encoder=LongEncoder();rt.embed=lambda text:pytest.fail('No inference for overflow')
    with pytest.raises(ValueError,match='token limit'):rt.embed_observed('synthetic')

def test_preprocessing_mismatch_rejected_before_encode():
    class Different(Encoder):
        def tokenize(self,texts):return {'input_ids':np.array([[101,999,102]])}
    rt=object.__new__(Runtime);rt.encoder=Different();rt.embed=lambda text:pytest.fail('No inference for mismatch')
    with pytest.raises(ValueError,match='preprocessing'):rt.embed_observed('synthetic')

def test_golden_wire_fixture():
    fixture=json.loads((Path(__file__).parent/'fixtures/embedding_v2.json').read_text(encoding='utf-8'))
    result=EmbeddingV2.model_validate_json(json.dumps(fixture['response']))
    assert result.content_sha256==text_hash(fixture['request']['text'])
    assert result.request_id==UUID(fixture['request']['request_id'])
    assert result.execution.id!=result.request_id
    assert result.vector==[1.]+[0.]*383


def test_v2_timeout_keeps_busy_and_audit_failure():
    import threading,time
    rt=ObservedRuntime();finish=threading.Event();original=rt.embed_observed
    def blocked(text):finish.wait(2);return original(text)
    rt.embed_observed=blocked
    with client(rt,deadline=.02) as c:
        assert c.post('/v2/embeddings',json=payload()).status_code==504
        assert c.post('/v2/embeddings',json=payload()).status_code==429
        finish.set()
    class BrokenAudit:
        def append(self,row):raise OSError('synthetic audit failure')
    with client(ObservedRuntime(),audit=BrokenAudit()) as c:
        result=c.post('/v2/embeddings',json=payload())
        assert result.status_code==503 and 'execution' not in result.json()

@pytest.mark.parametrize('change',[{'dimension':383},{'encoder':{**IDENTITY,'dimension':383}},
    {'token_count':257},{'truncated':True},{'preprocessing':'unknown'},
    {'token_ids_sha256':'invalid'},{'execution':{'id':'invalid','duration_ms':0.,'device':'cpu'}}])
def test_response_contract_rejects_invalid_provenance(change):
    fixture=json.loads((Path(__file__).parent/'fixtures/embedding_v2.json').read_text(encoding='utf-8'))
    with pytest.raises(ValidationError):EmbeddingV2.model_validate_json(json.dumps({**fixture['response'],**change}))


def test_v2_registered_source_binding(global_case,tmp_path):
    from test_inference_service import permission
    from src.inference_retrieval import build_index,RetrievalIndex
    case=global_case;rt=ObservedRuntime();out=tmp_path/'index'
    sha=build_index(case['root'],[permission(case)],out,rt,version='v2-contract-fixture',allow_fixture=True)
    index=RetrievalIndex(out/'index.json',sha,case['root'],rt,allow_fixture=True)
    body=payload(case['text']);body.pop('text');body['source_ref_id']=case['source']
    with client(rt,index=index) as c:
        result=c.post('/v2/embeddings',json=body)
        assert result.status_code==200,result.text
        assert result.json()['content_sha256']==text_hash(case['text'])
        body['content_sha256']='0'*64
        assert c.post('/v2/embeddings',json=body).status_code==503


def test_implicit_prompt_rejected_before_encode():
    encoder=Encoder();encoder.default_prompt_name='unreviewed-prefix'
    rt=object.__new__(Runtime);rt.encoder=encoder;rt.embed=lambda text:pytest.fail('Implicit prompts must not execute')
    with pytest.raises(ValueError,match='prompts'):rt.embed_observed('synthetic')

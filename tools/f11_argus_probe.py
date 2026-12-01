"""Read-only F11 binding reconstruction using Argus's actual production builder.

Executed in Argus's interpreter by evaluate_f11.py. No inference path exists.
The bounded stdout bundle is private controller input, not a diagnostic log.
"""
import hashlib
import json
from pathlib import Path
import socket
import sys

REQUEST = 'd5018f755fa4faf697afed7052fcc432dc6445f781c4b9aa7eafe1514a5bbbff'
TRACE = '70c315f653b57151b462d2335bda48589af9e82578c43382660f0b7ab4970f18'
PREFLIGHT = '2d76c573bd96bcf893933a14eed4ad0ff227358cf3c29f16f6edb6dd64d06d22'
CASE = 'global_scs_military'


def main():
    root=Path(sys.argv[1]).resolve()
    sys.path.insert(0,str(root/'backend'))
    def denied(*args,**kwargs):raise RuntimeError('F11 probe is offline/read-only')
    socket.socket.connect=denied;socket.socket.connect_ex=denied;socket.getaddrinfo=denied
    from evaluation.contracts import load_dataset,read_json,digest
    from evaluation.harness import prepare_case
    from evaluation.adapters import LocalOllamaAdapter
    from app.database import Database
    from app.clients.core import HTTPXCoreClient
    from app.services import article_classification,article_evidence,classification
    for owner,name in [(Database,'__init__'),(HTTPXCoreClient,'__init__'),(LocalOllamaAdapter,'__init__'),
        (article_classification,'checkpoint'),(article_evidence,'persist_evidence'),(classification,'claim'),(classification,'save')]:
        setattr(owner,name,denied)
    historical=root/'.validation/phase7h4f5f11'
    for name,expected in [('result.json',TRACE),('preflight.json',PREFLIGHT)]:
        if hashlib.sha256((historical/name).read_bytes()).hexdigest()!=expected:raise ValueError('Historical artifact changed')
    retained=read_json(historical/'result.json');preflight=read_json(historical/'preflight.json')
    dataset=load_dataset()
    if dataset.input_digest!=preflight['full_input_digest'] or dataset.gold_digest!=preflight['full_gold_digest']:
        raise ValueError('Original dataset changed')
    case=next(c for c in dataset.inputs.cases if c.id==CASE)
    prepared=prepare_case(case,prompt_contract_version=2)
    if prepared.blocked_reason or prepared.request.request_digest!=REQUEST:raise ValueError('Exact F11 request not reconstructed')
    text=case.article_text
    user=json.loads(prepared.request.payload['user_prompt'])
    if (not text.startswith('Fictional') or len(text)!=456 or len(text.encode())!=456
        or user['article_excerpt']!=text or user['excerpt_truncated'] or user['core_text_truncated']):
        raise ValueError('Exact permitted synthetic representation not established')
    rows=retained['predictions']
    if len(rows)!=1 or rows[0]['case_id']!=CASE or rows[0]['request_digest']!=REQUEST:raise ValueError('Historical trace binding mismatch')
    p=rows[0]
    if retained['prompt_digest']!=hashlib.sha256(prepared.request.payload['system_prompt'].encode()).hexdigest():
        raise ValueError('Prompt contract changed')
    if retained['response_schema_digest']!=digest(prepared.request.payload['response_schema']):raise ValueError('Response contract changed')
    binding=prepared.policy.model_dump(mode='json')
    trace={k:retained[k] for k in ['evaluation_id','model_identifier','model_artifact_digest','prompt_id','prompt_digest',
        'prompt_contract_version','classification_policy_id','classification_policy_version','response_schema_digest','started_at','finished_at']}
    trace.update({k:p[k] for k in ['status','validation_status','subject_states','geography_state','exclusion_states',
        'material_subject_connection','accepted_relevance_label','confidence','criterion_gold_available','expected_subject_states',
        'expected_label','indicators','timing']})
    trace.update(origin='retained_historical_ollama',artifact_sha256=TRACE,request_sha256=REQUEST,
        rationale_available=False,rendered_daemon_context_available=False,target='topic_conditioned_military_relevance_v1')
    result={'schema_version':'aic-f11-bound-case-v1','case_id':CASE,'synthetic':True,'text':text,
        'content_sha256':hashlib.sha256(text.encode()).hexdigest(),'content_utf8_bytes':456,
        'permission_basis':'Original repository-owned synthetic evaluation fixture; operator authorized exact-case local inference',
        'request_sha256':REQUEST,'case_input_sha256':prepared.request.input_digest,
        'evidence_sha256':prepared.record.evidence_digest,'evidence_id':str(prepared.record.evidence_id),
        'policy_binding_sha256':binding['binding_digest'],'descriptor_sha256':binding['descriptor_digest'],
        'historical':trace,'human_global_gold':None}
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))


if __name__=='__main__':main()

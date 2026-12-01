"""Small F11-only join: target differences are never classification disagreements."""
import hashlib
from pathlib import Path
import threading
from uuid import NAMESPACE_URL,uuid5
from .global_io import hash_string,encoded,now

REQUEST='d5018f755fa4faf697afed7052fcc432dc6445f781c4b9aa7eafe1514a5bbbff'
HEAD='a13cab03e3304a2966a5821115ec127078652cf54273e0c554e72cccbee330cd'
REVISION='1110a243fdf4706b3f48f1d95db1a4f5529b4d41'
ENCODER='cdf609f5ee2eeb7204517d51b88b8079fb53624531a28ee74c524b58acf36caa'
CONTENT='d401c0d35127042f42caf6cdf7bf37b8b98e8b82f27aa902a3be47fd1b777b8b'


def request_for(case):
    if (case.get('schema_version')!='aic-f11-bound-case-v1' or case.get('case_id')!='global_scs_military'
        or case.get('synthetic') is not True or case.get('request_sha256')!=REQUEST
        or case.get('human_global_gold') is not None):raise ValueError('Unsupported F11 case binding')
    text=case.get('text')
    if (not isinstance(text,str) or not text.startswith('Fictional') or len(text.encode())!=456
        or hashlib.sha256(text.encode()).hexdigest()!=case.get('content_sha256')
        or case.get('content_sha256')!=CONTENT
        or case.get('content_utf8_bytes')!=456):raise ValueError('Exact UTF-8 content revision required')
    for field in ('case_input_sha256','evidence_sha256','policy_binding_sha256','descriptor_sha256'):hash_string(case[field],field)
    historical=case['historical']
    if historical['request_sha256']!=REQUEST or historical['target']!='topic_conditioned_military_relevance_v1':
        raise ValueError('Historical request/target mismatch')
    correlation=str(uuid5(NAMESPACE_URL,'aic-f11-paired-v1/'+case['content_sha256']+'/'+REQUEST+'/'+HEAD))
    return {'request_id':correlation,'article_id':'argus-f11-global_scs_military','text':text,'source_ref_id':None,
        'content_sha256':case['content_sha256'],'authorized_for_processing':True,
        'handling_basis':'Operator-authorized exact original synthetic F11 fixture; research only'}


def diagnostic(case,shadow):
    body=request_for(case);history=case['historical']
    result=shadow.get('result') if shadow.get('status')=='succeeded' else None
    if result is not None:
        from .inference_contracts import Classification
        result=Classification.model_validate_json(encoded(result)).model_dump(mode='json')
        if (result['request_id']!=body['request_id'] or result['article_id']!=body['article_id']
            or result['content_sha256']!=body['content_sha256'] or result['classifier_sha256']!=HEAD
            or result['encoder']['revision']!=REVISION or result['encoder']['directory_sha256']!=ENCODER
            or result['task']!='global_defense_v1' or result['operational_authority'] is not False
            or result['probability_calibrated'] is not False or result['human_reference']['status']!='unavailable'):
            raise ValueError('Fresh AIC identity/scope mismatch')
    return {'schema_version':'aic-f11-paired-report-v1','case_id':case['case_id'],'correlation_id':body['request_id'],
        'content_sha256':body['content_sha256'],'synthetic':True,'operational_authority':False,
        'original_request_sha256':REQUEST,'case_input_sha256':case['case_input_sha256'],
        'evidence_sha256':case['evidence_sha256'],'policy_binding_sha256':case['policy_binding_sha256'],
        'descriptor_sha256':case['descriptor_sha256'],'historical':history,'fresh_aic':result,
        'aic_status':shadow['status'],'aic_unavailable_reason':shadow.get('reason'),
        'audit_sha256':shadow.get('audit_sha256'),'fresh_ollama_calls':0,'maximum_fresh_aic_calls':1,
        'comparison':{'equivalent_targets':False,'reason':'topic_military_predicate_is_not_global_defense_domain',
            'label_disagreement':None,'aic_classification_error':None,'missing_human_global_gold':True,
            'historical_criterion_false_negative':history['indicators']['subject_false_negative'],
            'historical_projector_inconsistent':history['indicators']['inconsistent_final_decision'],
            'new_abstention':None},  # Binary AIC has no abstain state; failures are availability, not labels.
        'status_counts':{'aic_unavailable':int(result is None),'aic_abstained':0,
            'historical_ollama_abstained':0,'incompatible_target_pairs':1,'missing_global_gold':1},
        'denominators':{'unique_synthetic_content_revisions':1,'independent_real_world_examples':0,
            'equivalent_target_pairs':0,'human_global_gold_examples':0},
        'empirical_accuracy':None,'reliability_improvement_established':False,
        'limits':['Historical and fresh runs are asynchronous, not a paired latency benchmark',
            'No historical rationale or rendered daemon context recovered; generation cause remains unknown',
            'Synthetic fixture and uncalibrated AIC score cannot establish operational reliability']}


def claim_authorization(directory,body):
    directory=Path(directory);directory.parent.mkdir(parents=True,exist_ok=True)
    directory.mkdir()  # Exclusive; failures never restore permission.
    (directory/'operation.json').write_bytes(encoded({'schema_version':'aic-f11-single-call-v1','at':now(),
        'correlation_id':body['request_id'],'content_sha256':body['content_sha256'],'head_sha256':HEAD,
        'maximum_fresh_aic_calls':1,'fresh_ollama_calls':0,'state':'authorization_consumed_before_attempt',
        'authorization':'User Phase 3D reply: retained F11 trace and exactly one fresh isolated AIC classification'}))


class SingleInference:
    """One classified text only. Embedding/retrieval endpoints cannot consume more."""
    def __init__(self,runtime,directory):
        self.runtime=runtime;self.directory=Path(directory);self.lock=threading.Lock();self.used=False
        self.identity=runtime.identity;self.head_sha256=runtime.head_sha256;self.head=runtime.head

    def classify(self,text):
        if hashlib.sha256(text.encode()).hexdigest()!=CONTENT:raise ValueError('Only the exact authorized content')
        with self.lock:
            if self.used:raise ValueError('One-call budget exhausted')
            self.used=True
            with (self.directory/'dispatch.json').open('xb') as stream:
                stream.write(encoded({'at':now(),'content_sha256':CONTENT,'state':'slot_consumed_before_inference'}))
        return self.runtime.classify(text)

    def embed(self,text):raise ValueError('Additional model inference is not authorized')

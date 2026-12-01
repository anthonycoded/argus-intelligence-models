"""F11 joins/budgets with fake scores only; never load or infer with a real model."""
from copy import deepcopy
import hashlib
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID,uuid4
import pytest
from src.f11_evaluation import (request_for,diagnostic,claim_authorization,SingleInference,
    CONTENT,HEAD,REVISION,ENCODER)
from src.inference_contracts import Classification
from tools import evaluate_f11


@pytest.fixture(scope='module')
def case():
    root=Path(__file__).resolve().parents[2]/'argus'
    if not (root/'.venv/Scripts/python.exe').exists():pytest.skip('Adjacent Argus interpreter required for exact archived-contract reconstruction')
    return evaluate_f11.bound_case(root)


def shadow(case):
    body=request_for(case)
    result=Classification(request_id=UUID(body['request_id']),article_id=body['article_id'],content_sha256=CONTENT,
        training_origin='synthetic_fixture',classifier_sha256=HEAD,source_artifact_sha256='4'*64,
        encoder=dict(name='sentence-transformers/all-MiniLM-L6-v2',revision=REVISION,directory_sha256=ENCODER,
            dimension=384,max_sequence_length=256,normalized=True),defense_score=.75,threshold=.5,prediction='defense',
        human_reference={'status':'unavailable'},execution={'id':uuid4(),'duration_ms':1.}).model_dump(mode='json')
    return {'status':'succeeded','result':result,'audit_sha256':'a'*64}


def test_exact_original_binding_and_stable_correlation(case):
    a=request_for(case);b=request_for(deepcopy(case))
    assert a==b and hashlib.sha256(a['text'].encode()).hexdigest()==CONTENT
    assert case['historical']['artifact_sha256']=='70c315f653b57151b462d2335bda48589af9e82578c43382660f0b7ab4970f18'
    assert case['historical']['subject_states']==[{'id':'reported_military_activity','state':'not_met'}]
    assert case['historical']['rationale_available'] is False


@pytest.mark.parametrize('change',['stale','rehash','real','gold','request'])
def test_invalid_content_and_false_gold_fail_before_dispatch(case,change):
    c=deepcopy(case)
    if change in {'stale','rehash'}:
        c['text']=c['text'][:-1]+'!'
        if change=='rehash':c['content_sha256']=hashlib.sha256(c['text'].encode()).hexdigest()
    if change=='real':c['synthetic']=False
    if change=='gold':c['human_global_gold']={'defense_label':'defense'}
    if change=='request':c['request_sha256']='0'*64
    with pytest.raises(ValueError):request_for(c)


def test_incompatible_labels_never_become_disagreement_or_accuracy(case):
    report=diagnostic(case,shadow(case))
    assert report['historical']['accepted_relevance_label']=='unrelated'
    assert report['fresh_aic']['prediction']=='defense'
    assert not report['comparison']['equivalent_targets']
    assert report['comparison']['label_disagreement'] is None and report['comparison']['aic_classification_error'] is None
    assert report['comparison']['historical_criterion_false_negative'] is True
    assert report['comparison']['historical_projector_inconsistent'] is False
    assert report['denominators']['independent_real_world_examples']==0 and report['empirical_accuracy'] is None
    assert case['text'] not in str(report)


@pytest.mark.parametrize('field',['content_sha256','classifier_sha256'])
def test_mismatched_fresh_identity_is_rejected(case,field):
    result=shadow(case);result['result'][field]='0'*64
    with pytest.raises(ValueError):diagnostic(case,result)


def test_missing_or_failed_aic_is_separate_from_negative_and_abstention(case):
    r=diagnostic(case,{'status':'unavailable','reason':'timeout'})
    assert r['fresh_aic'] is None and r['aic_unavailable_reason']=='timeout'
    assert r['comparison']['aic_classification_error'] is None
    assert r['comparison']['new_abstention'] is None and r['status_counts']['aic_unavailable']==1
    assert r['status_counts']['aic_abstained']==0
    assert r['denominators']['human_global_gold_examples']==0


def test_single_call_receipt_and_failure_are_not_resettable(case,tmp_path):
    body=request_for(case);directory=tmp_path/'receipt';claim_authorization(directory,body)
    original=(directory/'operation.json').read_bytes()
    with pytest.raises(FileExistsError):claim_authorization(directory,body)
    calls=[]
    def fails(text):calls.append(text);raise ValueError('Synthetic model failure')
    rt=SimpleNamespace(identity={},head_sha256=HEAD,head={},classify=fails)
    guard=SingleInference(rt,directory)
    with pytest.raises(ValueError):guard.embed(body['text'])
    with pytest.raises(ValueError):guard.classify(body['text'])
    with pytest.raises(ValueError,match='exhausted'):guard.classify(body['text'])
    with pytest.raises(FileExistsError):SingleInference(rt,directory).classify(body['text'])
    assert len(calls)==1 and (directory/'operation.json').read_bytes()==original


def test_consumed_cli_refuses_before_model_loading(case,tmp_path,monkeypatch):
    directory=tmp_path/'data/inference/phase3d-f11-authorized-call'
    claim_authorization(directory,request_for(case))
    monkeypatch.setattr(evaluate_f11,'ROOT',tmp_path)
    monkeypatch.setattr(evaluate_f11,'bound_case',lambda root:case)
    monkeypatch.setattr(evaluate_f11,'Runtime',lambda *a:pytest.fail('Consumed authorization must block model loading'))
    monkeypatch.setattr('sys.argv',['evaluate_f11.py','--argus','unused','--core','unused','--head','unused',
        '--encoder','unused','--execute-authorized-aic-once'])
    with pytest.raises(FileExistsError):evaluate_f11.main()

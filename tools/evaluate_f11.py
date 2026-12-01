"""Exact retained F11 trace + ONE authorized fresh AIC call. Never calls Ollama.

The fixed receipt is deliberately not resettable from this CLI. A failed attempt
also consumes authorization; any further model inference needs separate approval.
"""
import argparse
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import threading
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.global_io import encoded,now
from src.f11_evaluation import request_for,diagnostic,claim_authorization,SingleInference,HEAD,REVISION,ENCODER
from src.inference_runtime import Runtime
from src.inference_service import create_app
from src.inference_audit import Audit

ROOT=Path(__file__).resolve().parents[1]
CORE_PROGRAM=r'''
import sys,json,asyncio
sys.path.insert(0,'backend')
from app.clients.aic1_client import AIC1Client
from app.services.aic_shadow import ShadowJournal,record_shadow
a=json.loads(sys.stdin.read())
async def run():
    client=AIC1Client(a['url'],a['token'],head_sha=a['head'],revision=a['revision'],encoder_sha=a['encoder'],timeout=10)
    # No invented global-scope Ollama observation is sent to compare().
    r=await record_shadow(client,ShadowJournal(a['journal']),a['body'],None,'phase3d-authorized-synthetic-f11')
    print(json.dumps(r))
asyncio.run(run())
'''


def bound_case(argus):
    result=subprocess.run([str(argus/'.venv/Scripts/python.exe'),'-I','-B',str(ROOT/'tools/f11_argus_probe.py'),str(argus)],
        cwd=argus,capture_output=True,text=True,encoding='utf-8',timeout=45)
    if result.returncode or len(result.stdout.encode())>65536:raise ValueError('Read-only Argus binding reconstruction failed')
    case=json.loads(result.stdout);request_for(case)
    return case


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--argus',type=Path,required=True);parser.add_argument('--core',type=Path,required=True)
    parser.add_argument('--head',type=Path);parser.add_argument('--encoder',type=Path)
    parser.add_argument('--execute-authorized-aic-once',action='store_true')
    args=parser.parse_args();case=bound_case(args.argus.resolve());body=request_for(case)
    if not args.execute_authorized_aic_once:
        print(json.dumps({'request_id':body['request_id'],'content_sha256':case['content_sha256'],
            'exact_original_request':case['request_sha256'],'synthetic':True,'historical':case['historical'],
            'targets_equivalent':False,'fresh_inference_calls':0},allow_nan=False));return
    if args.head is None or args.encoder is None:parser.error('Pinned local numeric head and encoder required')
    directory=ROOT/'data/inference/phase3d-f11-authorized-call'
    claim_authorization(directory,body)
    rt=Runtime(args.head,HEAD,args.encoder,REVISION)
    if rt.identity['directory_sha256']!=ENCODER:raise ValueError('Pinned encoder tree mismatch')
    sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    token=secrets.token_urlsafe(32)
    app=create_app(token=token,runtime=SingleInference(rt,directory),audit=Audit(directory/'aic.sqlite3'),host=f'127.0.0.1:{port}',deadline=10)
    import uvicorn
    server=uvicorn.Server(uvicorn.Config(app,log_level='error',access_log=False,proxy_headers=False))
    worker=threading.Thread(target=server.run,kwargs={'sockets':[sock]},daemon=True);worker.start()
    try:
        for _ in range(200):
            if server.started:break
            time.sleep(.05)
        if not server.started:raise ValueError('Ephemeral AIC service did not start')
        arguments={'url':f'http://127.0.0.1:{port}','token':token,'head':HEAD,'revision':REVISION,'encoder':ENCODER,
            'journal':str(directory/'core-shadow.sqlite3'),'body':body}
        env=os.environ.copy();env.pop('PYTHONPATH',None);env['PYTHONDONTWRITEBYTECODE']='1'
        process=subprocess.run([str(args.core.resolve()/'.venv/Scripts/python.exe'),'-I','-B','-c',CORE_PROGRAM],
            cwd=args.core,env=env,input=json.dumps(arguments),capture_output=True,text=True,timeout=30)
        if process.returncode:raise ValueError('Core shadow attempt failed; authorization stays consumed')
        shadow=json.loads(process.stdout);report=diagnostic(case,shadow)
        service_events=Audit(directory/'aic.sqlite3').read()
        if len(service_events)>1:raise ValueError('Unexpected extra AIC service event')
        report['observed_successful_service_events']=len(service_events)
        (directory/'report.json').write_bytes(encoded(report))
        print(json.dumps({'report_path':str(directory/'report.json'),'status':report['aic_status'],
            'aic_score':report['fresh_aic']['defense_score'] if report['fresh_aic'] else None,
            'aic_prediction':report['fresh_aic']['prediction'] if report['fresh_aic'] else None,
            'content_sha256':report['content_sha256'],'equivalent_target_pairs':0,'real_world_examples':0,
            'fresh_ollama_calls':0,'observed_successful_service_events':len(service_events)}))
    finally:server.should_exit=True;worker.join(15);sock.close()


if __name__=='__main__':main()

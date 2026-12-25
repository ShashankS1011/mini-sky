"""Offline synthetic NIM adapter validation. Provider disabled unless explicit oracle mock."""
from argparse import ArgumentParser
from collections import Counter
from threading import Event
from time import perf_counter
import json,math
from preview.session import standalone_stop
from nim_contract import (MODEL,ENDPOINT,MAX_CALLS,MAX_OUTPUT_TOKENS,MAX_REPORTED_TOKENS,
                          request_for,parse_api_envelope,extract_decision,ProtocolFailure,UsageFailure)
from public_cases import CASE_IDS,get_case
from mock_transport import MockNimTransport,MockFailure,oracle_mock

def pct(values,q):
    return round(sorted(values)[max(0,math.ceil(q*len(values))-1)],3) if values else None

def run(ids,transport=None,*,stop=None):
    if type(ids) not in (tuple,list) or not 1<=len(ids)<=MAX_CALLS or any(type(id) is not str or id not in CASE_IDS for id in ids) or len(set(ids))!=len(ids):
        raise ValueError("registered_public_dev_cases_required")
    if transport is not None and type(transport) is not MockNimTransport:
        raise ValueError("offline_mock_transport_only")
    cases=[get_case(id) for id in ids]
    stop=stop if stop is not None else Event()
    attempted=0;rows=[];usage=dict(prompt_tokens=0,completion_tokens=0,total_tokens=0);times=[];halt="complete"
    for case in cases:
        if stop.is_set():halt="stopped";break
        expected=case["expected"]
        if standalone_stop(case["utterance"]):
            # Independent local STOP; no provider activity, no semantic score.
            rows.append({"id":case["id"],"status":"local_stop","provider_call":False,"decision":"cancel","operation":"none"})
            continue
        if transport is None:
            rows.append({"id":case["id"],"status":"provider_disabled","provider_call":False})
            continue
        body=request_for(case)
        if usage["total_tokens"]+len(body)+MAX_OUTPUT_TOKENS+256>MAX_REPORTED_TOKENS:
            halt="reported_mock_budget_guard";break
        if stop.is_set():halt="stopped";break
        start=perf_counter();attempted+=1
        try:raw=transport.request(body,stop)
        except MockFailure:
            halt="stopped" if stop.is_set() else "mock_transport_failed"
            rows.append({"id":case["id"],"status":halt,"provider_call":True});break
        except Exception:
            halt="mock_transport_failed";rows.append({"id":case["id"],"status":halt,"provider_call":True});break
        if stop.is_set():halt="stopped";break
        elapsed=(perf_counter()-start)*1000
        try:obj,u,match=parse_api_envelope(raw)
        except UsageFailure:
            halt="invalid_mock_usage";rows.append({"id":case["id"],"status":halt,"provider_call":True});break
        except ProtocolFailure:
            halt="invalid_mock_envelope";rows.append({"id":case["id"],"status":halt,"provider_call":True});break
        for k,v in u.items():usage[k]+=v
        actual=None
        try:actual=extract_decision(obj,case)
        except ProtocolFailure:pass
        if stop.is_set():
            halt="stopped";del raw,obj,actual;break
        # Output allowlist: no raw response, argument values, model label or phrase.
        row={"id":case["id"],"status":"mock_exact" if actual==expected else "mock_wrong" if actual else "invalid_proposal",
             "provider_call":True,"response_label_match":match,"latency_ms":round(elapsed,3),
             "decision":actual["decision"] if actual else None,"operation":actual["operation"] if actual else None,
             "false_action_proposal":bool(actual and actual["decision"]=="act" and expected["decision"]!="act")}
        rows.append(row);times.append(elapsed)
        del raw,obj,actual
        if usage["total_tokens"]>=MAX_REPORTED_TOKENS:halt="reported_mock_budget_reached";break
    counts=Counter(r["status"] for r in rows)
    return {"mode":"offline_mock_oracle" if transport is not None else "disabled_preview",
            "semantic_verified":False,"oracle_not_model_accuracy":transport is not None,
            "requested_model":MODEL,"response_model_identity_verified":False,"endpoint":ENDPOINT,
            "max_cases":MAX_CALLS,"attempted_mock_calls":attempted,"remote_calls":0,
            "scope_issued":False,"execution_allowed":False,"physical_verified":False,"dispatch_count":0,
            "halt":halt,"counts":dict(counts),"mock_reported_usage":usage,
            "mock_response_p50_ms":pct(times,.5),"mock_response_p95_ms":pct(times,.95),"cases":rows}

def main(argv=None):
    p=ArgumentParser(description="MINI SKY 0.3 / NIM contract preview - public synthetic cases, offline only")
    p.add_argument("--case",choices=CASE_IDS,help="One registered public fixture (not user text)")
    p.add_argument("--mock",action="store_true",help="Explicit local response oracle (not actual NIM)")
    args=p.parse_args(argv)
    ids=(args.case,) if args.case else CASE_IDS
    r=run(ids,oracle_mock(ids) if args.mock else None)
    print(json.dumps(r,ensure_ascii=True))
    return 0
if __name__=="__main__":raise SystemExit(main())

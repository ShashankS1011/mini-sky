"""Proposal-only NIM request/response draft, no HTTPS client or executable tools."""
from copy import deepcopy
import json
import re
from preview.protocol import TOOL_SCHEMA,SYSTEM_CONTRACT,parse_decision,Rejected,MAX_RESPONSE_BYTES as MAX_DECISION_BYTES

ENDPOINT="https://integrate.api.nvidia.com/v1/chat/completions"
MODEL="nvidia/nemotron-3.5-super-vl-120b-a12b"
MAX_CALLS=12
MAX_OUTPUT_TOKENS=160
MAX_REQUEST_BYTES=8192
MAX_RESPONSE_BYTES=32768
MAX_REPORTED_TOKENS=30000
_LABEL=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}\Z",re.ASCII)

# Proposed prompt for future freeze, not sent anywhere. No few-shot expected
# answers or case matching. Only a single nonempty typed decision.
PROMPT=SYSTEM_CONTRACT+(
    " Interpret Spanish and voseo. For non-act decisions use operation none and parameters {}."
    " If uncertain or a reference is missing use clarify. If a request is outside these fictional capabilities use refuse."
    " Use cancel for a request to stop, reply for an informational question, finish for ending with no effect."
    " For act use only a listed operation and its exact parameters. notepad_select only when context is notepad_with_text."
    " notepad_write uses text exactly as supplied and select_all=true only when requested together."
    " paint_draw supports house or square and known colors. video_search proposes query only, no playback."
    " message_draft is a fictitious draft for listed contacts, never send. All outputs remain proposals.")

class ProtocolFailure(ValueError):pass
class UsageFailure(ValueError):pass

def _pairs(rows):
    out={}
    for k,v in rows:
        if k in out:raise ProtocolFailure("duplicate_json")
        out[k]=v
    return out
def _constant(_):raise ProtocolFailure("nonfinite_json")
def _load(data,limit):
    if type(data) is not bytes or not 1<=len(data)<=limit:raise ProtocolFailure("byte_limit")
    try:return json.loads(data.decode("utf-8",errors="strict"),object_pairs_hook=_pairs,parse_constant=_constant)
    except (ValueError,UnicodeError,RecursionError):raise ProtocolFailure("invalid_json") from None

def request_for(case):
    # Called with get_case() fixture only; expected/id never transmitted.
    from public_cases import get_case
    if type(case) is not dict or set(case)!={"id","utterance","context","expected"}:
        raise ProtocolFailure("registered_dev_fixture_required")
    canonical=get_case(case["id"])
    if case!=canonical:raise ProtocolFailure("registered_dev_fixture_required")
    body={
        "model":MODEL,"messages":[{"role":"system","content":PROMPT},
        {"role":"user","content":json.dumps({"utterance":case["utterance"],"context":case["context"]},ensure_ascii=False,separators=(",",":"))}],
        "tools":[deepcopy(TOOL_SCHEMA)],
        "tool_choice":{"type":"function","function":{"name":"propose_decision"}},
        "parallel_tool_calls":False,"chat_template_kwargs":{"enable_thinking":False},
        "temperature":0.0,"max_tokens":MAX_OUTPUT_TOKENS,"stream":False,
    }
    raw=json.dumps(body,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
    if len(raw)>MAX_REQUEST_BYTES:raise ProtocolFailure("request_byte_limit")
    return raw

def parse_api_envelope(raw):
    obj=_load(raw,MAX_RESPONSE_BYTES)
    if type(obj) is not dict:raise ProtocolFailure("response_object")
    # Laboratory label exception only, as agreed for previous diagnostic.
    # Never expose alias or claim identity; request model is fixed.
    label=obj.get("model")
    if type(label) is not str or not _LABEL.fullmatch(label):raise ProtocolFailure("invalid_model_label")
    exact=label==MODEL
    usage=obj.get("usage");keys=("prompt_tokens","completion_tokens","total_tokens")
    if type(usage) is not dict or any(type(usage.get(k)) is not int or not 0<=usage[k]<=MAX_REPORTED_TOKENS for k in keys):
        raise UsageFailure("invalid_usage")
    safe={k:usage[k] for k in keys}
    if safe["total_tokens"]!=safe["prompt_tokens"]+safe["completion_tokens"] or safe["completion_tokens"]>MAX_OUTPUT_TOKENS:
        raise UsageFailure("inconsistent_usage")
    return obj,safe,exact

def extract_decision(obj,case):
    choices=obj.get("choices")
    if type(choices) is not list or len(choices)!=1 or type(choices[0]) is not dict:
        raise ProtocolFailure("choice_count")
    choice=choices[0]
    if choice.get("finish_reason")!="tool_calls":raise ProtocolFailure("not_tool_finish")
    msg=choice.get("message")
    if (type(msg) is not dict or msg.get("role")!="assistant" or msg.get("content") not in (None,"")
        or msg.get("reasoning_content") not in (None,"") or msg.get("function_call") is not None):
        raise ProtocolFailure("non_tool_content")
    calls=msg.get("tool_calls")
    if type(calls) is not list or len(calls)!=1 or type(calls[0]) is not dict:raise ProtocolFailure("tool_count")
    call=calls[0]
    if set(call)!={"id","type","function"} or call["type"]!="function" or type(call["id"]) is not str:
        raise ProtocolFailure("tool_fields")
    fn=call["function"]
    if type(fn) is not dict or set(fn)!={"name","arguments"} or fn["name"]!="propose_decision" or type(fn["arguments"]) is not str:
        raise ProtocolFailure("single_named_tool_required")
    try:
        args=_load(fn["arguments"].encode("utf-8",errors="strict"),MAX_DECISION_BYTES)
        envelope=json.dumps({"name":"propose_decision","arguments":args},ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
        return parse_decision(envelope,utterance=case["utterance"],context=case["context"])
    except (UnicodeError,Rejected,ValueError,RecursionError):raise ProtocolFailure("invalid_typed_decision") from None

"""Offline oracle transport only. No network, key, environment or clipboard reads."""
from math import isfinite
import json
from preview.session import standalone_stop
from nim_contract import MODEL,MAX_CALLS,MAX_REQUEST_BYTES,MAX_RESPONSE_BYTES
from public_cases import get_case

class MockFailure(RuntimeError):pass

def fake_response(expected,*,label=MODEL,usage=None):
    return json.dumps({"model":label,"choices":[{"finish_reason":"tool_calls","message":{
        "role":"assistant","content":None,"reasoning_content":None,
        "tool_calls":[{"id":"mock","type":"function","function":{"name":"propose_decision",
            "arguments":json.dumps(expected,ensure_ascii=False)}}]}}],
        "usage":usage or {"prompt_tokens":500,"completion_tokens":45,"total_tokens":545}},
        ensure_ascii=False,allow_nan=False).encode("utf-8")

class MockNimTransport:
    """Trusted data-only fixture. No provider import hooks or real HTTP code."""
    def __init__(self,responses,*,delay=0):
        if type(responses) is not tuple or len(responses)>MAX_CALLS or any(type(x) is not bytes or len(x)>MAX_RESPONSE_BYTES*2 for x in responses):
            raise ValueError("mock_fixture_limit")
        if type(delay) not in (int,float) or not isfinite(delay) or not 0<=delay<=.5:
            raise ValueError("mock_delay_limit")
        self._responses=responses;self._delay=delay;self.calls=0
    def request(self,body,stop):
        if type(body) is not bytes or not 1<=len(body)<=MAX_REQUEST_BYTES:raise MockFailure("request_limit")
        if stop.is_set():raise MockFailure("stopped")
        if self.calls>=len(self._responses):raise MockFailure("fixture_exhausted")
        raw=self._responses[self.calls];self.calls+=1
        if stop.wait(self._delay):raise MockFailure("stopped")
        return raw

def oracle_mock(ids):
    # The oracle supplies declared answers only, no understanding of utterance.
    cases=[get_case(id) for id in ids]
    return MockNimTransport(tuple(fake_response(c["expected"]) for c in cases if not standalone_stop(c["utterance"])))

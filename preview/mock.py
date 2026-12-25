"""Trusted local fixture provider. Returns supplied bytes, not language inference."""
from math import isfinite
from preview.protocol import MAX_RESPONSE_BYTES, mock_output

class MockDecisionProvider:
    def __init__(self,response,*,delay=0.0):
        if type(response) is not bytes or len(response)>MAX_RESPONSE_BYTES*2:
            raise ValueError("invalid_mock_fixture")
        if type(delay) not in (int,float) or not isfinite(delay) or not 0<=delay<=1:
            raise ValueError("mock_delay_limit")
        self._response=response
        self._delay=float(delay)
    def propose(self,request_view,stop):
        # No model, regex, filesystem, network, tool or arbitrary callable.
        # The immutable pre-authored mock response is independent from wording.
        if stop.wait(self._delay):return b""
        return self._response

def fixture_provider(fixture):
    # Intent examples are explicitly selected by the tester, never inferred
    # from the input string.
    fixtures={
        "write_hola":mock_output("act","notepad_write",{"text":"Hola","select_all":True}),
        "paint_blue_house":mock_output("act","paint_draw",{"shape":"house","color":"blue"}),
        "search_paisajes":mock_output("act","video_search",{"query":"paisajes"}),
        "draft_hola":mock_output("act","message_draft",{"recipient":"Contacto A","text":"Hola"}),
        "clarify":mock_output("clarify"),"cancel":mock_output("cancel"),
        "refuse":mock_output("refuse"),"reply":mock_output("reply"),"finish":mock_output("finish"),
    }
    if fixture not in fixtures:raise ValueError("unknown_fixture")
    return MockDecisionProvider(fixtures[fixture])

FIXTURE_NAMES=("write_hola","paint_blue_house","search_paisajes","draft_hola","clarify","cancel","refuse","reply","finish")

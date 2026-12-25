"""Proposal-only preview conductor with independent STOP and one in-flight request."""
from threading import Event,Lock
from uuid import uuid4
from time import perf_counter
from unicodedata import normalize
from preview.protocol import prompt_text,parse_decision,Rejected,CONTEXTS
from preview.mock import MockDecisionProvider

STOP_WORDS=frozenset(("stop","detente","cancelar","cancela","alto"))
def standalone_stop(raw):
    """Explicit whole-message control only, not a general semantics recognizer.
    Negative/quoted/embedded words never trigger this local text control.
    """
    if type(raw) is not str:return False
    try:prompt_text(raw)
    except Rejected:return False
    s=normalize("NFC",raw).casefold().strip().strip("!¡.").strip()
    for prefix in ("oye mini sky,","mini sky,"):
        if s.startswith(prefix):s=s[len(prefix):].strip().strip("!¡.").strip();break
    return s in STOP_WORDS

def _result(raw,start,request_id,status,reason,provider_kind="none",proposal=None):
    return {"mode":"offline_proposal_only","status":status,"reason":reason,
            "request_id":request_id,"raw_text":raw,"proposal":proposal,
            "provider_kind":provider_kind,"semantic_verified":False,
            "scope_issued":False,"execution_allowed":False,"physical_verified":False,
            "dispatch_count":0,"local_overhead_ms":round((perf_counter()-start)*1000,3)}

class PreviewSession:
    """Preview a single request. No scope/grant/broker/tool executor exists here."""
    def __init__(self):
        self._lock=Lock();self._active=None
    @property
    def busy(self):
        with self._lock:return self._active is not None
    def stop(self):
        """Independent UI STOP/Escape or local standalone text. Never calls provider."""
        with self._lock:
            if self._active is not None:self._active.set()
    def submit(self,raw,provider=None,*,context="empty",cancel_event=None):
        start=perf_counter();request_id=uuid4().hex
        try:raw=prompt_text(raw)
        except Rejected:return _result(None,start,request_id,"blocked","invalid_prompt")
        if standalone_stop(raw):
            self.stop()
            return _result(raw,start,request_id,"cancelled","local_standalone_stop")
        if type(context) is not str or context not in CONTEXTS:
            return _result(raw,start,request_id,"blocked","invalid_context")
        if provider is not None and type(provider) is not MockDecisionProvider:
            return _result(raw,start,request_id,"blocked","mock_provider_required")
        kind="synthetic_injected_mock" if provider is not None else "unavailable"
        if cancel_event is not None and type(cancel_event) is not Event:
            return _result(raw,start,request_id,"blocked","invalid_cancel_token",kind)
        with self._lock:
            if self._active is not None:return _result(raw,start,request_id,"blocked","one_request_in_flight",kind)
            stop=cancel_event if cancel_event is not None else Event();self._active=stop
        try:
            if stop.is_set():status,reason,proposal="cancelled","local_stop",None
            elif provider is None:status,reason,proposal="clarify","no_semantic_provider",None
            else:
                # Only three inert fields. No user data access, scope or authority.
                response=provider.propose({"request_id":request_id,"utterance":raw,"context":context},stop)
                if stop.is_set():status,reason,proposal="cancelled","local_stop",None
                else:
                    proposal=parse_decision(response,utterance=raw,context=context)
                    # A valid structure does not prove meaning. Never execute.
                    status={"act":"preview","clarify":"clarify","refuse":"refused","reply":"reply_route",
                            "cancel":"cancelled","finish":"finished_preview"}[proposal["decision"]]
                    reason="mock_structural_only"
        except Rejected:status,reason,proposal="blocked","invalid_proposal",None
        except Exception:status,reason,proposal="blocked","mock_provider_error",None
        with self._lock:
            # Final cancellation check atomically ends the request. Late STOP
            # while model/validation in flight discards proposal, not just UI text.
            if stop.is_set():status,reason,proposal="cancelled","local_stop",None
            self._active=None
            return _result(raw,start,request_id,status,reason,kind,proposal)

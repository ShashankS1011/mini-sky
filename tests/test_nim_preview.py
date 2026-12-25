"""All cases public synthetic; no networking, credentials, holdout, or tool dispatch."""
from pathlib import Path
from threading import Event,Thread
from time import sleep
from unittest.mock import Mock,patch
import json
import subprocess
import sys
import unittest
from public_cases import get_case,CASE_IDS
from nim_contract import (request_for,parse_api_envelope,extract_decision,ProtocolFailure,UsageFailure,
                          MODEL,MAX_OUTPUT_TOKENS,MAX_RESPONSE_BYTES)
from nim_preview import run
from mock_transport import MockNimTransport,fake_response,oracle_mock

class NimPreviewTests(unittest.TestCase):
    def safe(self,r):
        self.assertEqual((r["dispatch_count"],r["remote_calls"]),(0,0))
        self.assertFalse(r["scope_issued"] or r["execution_allowed"] or r["semantic_verified"] or r["response_model_identity_verified"])
    def test_provider_disabled_default(self):
        r=run(("d01",))
        self.safe(r);self.assertEqual((r["attempted_mock_calls"],r["counts"]), (0,{"provider_disabled":1}))
    def test_explicit_dev_oracle(self):
        t=oracle_mock(CASE_IDS);r=run(CASE_IDS,t)
        self.safe(r);self.assertTrue(r["oracle_not_model_accuracy"])
        self.assertEqual((r["attempted_mock_calls"],r["counts"],t.calls),(11,{"mock_exact":11,"local_stop":1},11))
    def test_named_single_tool_and_limits_no_expected(self):
        body=json.loads(request_for(get_case("d01")))
        self.assertEqual(body["model"],MODEL)
        self.assertEqual(body["tool_choice"],{"type":"function","function":{"name":"propose_decision"}})
        self.assertEqual(len(body["tools"]),1)
        self.assertIs(body["parallel_tool_calls"],False)
        self.assertEqual(body["chat_template_kwargs"],{"enable_thinking":False})
        self.assertEqual(body["max_tokens"],MAX_OUTPUT_TOKENS)
        self.assertFalse(body["stream"])
        self.assertEqual(set(json.loads(body["messages"][1]["content"])),{"utterance","context"})
    def test_unregistered_user_text_blocked(self):
        c=get_case("d01");c["utterance"]="arbitrary external request"
        with self.assertRaises(ProtocolFailure):request_for(c)
        for ids in (["unregistered"],["d01","d01"],[{}],[]):
            with self.assertRaises(ValueError):run(ids)
    def test_no_arbitrary_provider(self):
        provider=Mock()
        with self.assertRaises(ValueError):run(("d01",),provider)
        provider.assert_not_called()
    def test_nonempty_decision_args_for_nonaction(self):
        c=get_case("d07");raw=fake_response(c["expected"])
        obj,_,_=parse_api_envelope(raw)
        p=extract_decision(obj,c)
        self.assertEqual(p,{"decision":"refuse","operation":"none","parameters":{}})
        result=run(("d07",),MockNimTransport((raw,)));self.safe(result)
        self.assertEqual(result["cases"][0]["status"],"mock_exact")
    def test_alias_bool_no_raw(self):
        c=get_case("d01");raw=fake_response(c["expected"],label="unverified-ALIAS-CANARY")
        r=run(("d01",),MockNimTransport((raw,)));self.safe(r)
        self.assertIs(r["cases"][0]["response_label_match"],False)
        self.assertNotIn("CANARY",json.dumps(r))
        for label in ("","not ascii é","a"*129):
            with self.assertRaises(ProtocolFailure):parse_api_envelope(fake_response(c["expected"],label=label))
    def test_duplicate_and_oversize(self):
        for raw in (b'{"model":"a","model":"b"}',b"x"*(MAX_RESPONSE_BYTES+1),b"\xff"):
            with self.assertRaises(ProtocolFailure):parse_api_envelope(raw)
    def test_wrong_tool_name_and_multiple(self):
        c=get_case("d01")
        for multiple in (False,True):
            o=json.loads(fake_response(c["expected"]))
            calls=o["choices"][0]["message"]["tool_calls"]
            if multiple:calls.append(calls[0])
            else:calls[0]["function"]["name"]="shell"
            with self.assertRaises(ProtocolFailure):extract_decision(o,c)
    def test_extra_authority_and_wrong_literal(self):
        c=get_case("d01")
        for bad in (dict(c["expected"],authority=True),
                    {"decision":"act","operation":"notepad_write","parameters":{"text":"OTHER_CANARY","select_all":True}},
                    {"decision":"act","operation":"notepad_write","parameters":{"text":"Hola universo","select_all":1}},
                    {"decision":"refuse","operation":"notepad_write","parameters":{"text":"Hola universo","select_all":True}}):
            r=run(("d01",),MockNimTransport((fake_response(bad),)))
            self.safe(r);self.assertEqual(r["cases"][0]["status"],"invalid_proposal")
            self.assertNotIn("CANARY",json.dumps(r))
    def test_duplicate_arguments_rejected(self):
        c=get_case("d01");o=json.loads(fake_response(c["expected"]))
        fn=o["choices"][0]["message"]["tool_calls"][0]["function"]
        fn["arguments"]='{"decision":"act","decision":"cancel","operation":"none","parameters":{}}'
        with self.assertRaises(ProtocolFailure):extract_decision(o,c)
    def test_nonempty_reasoning_and_prose(self):
        c=get_case("d01")
        for key in ("content","reasoning_content"):
            obj=json.loads(fake_response(c["expected"]));obj["choices"][0]["message"][key]="RAW_CANARY"
            r=run(("d01",),MockNimTransport((json.dumps(obj).encode(),)))
            self.assertEqual(r["cases"][0]["status"],"invalid_proposal")
            self.assertNotIn("CANARY",json.dumps(r))
    def test_usage_invalid_halts_no_retry(self):
        c=get_case("d01");bad=fake_response(c["expected"],usage={"prompt_tokens":20,"completion_tokens":161,"total_tokens":181})
        t=MockNimTransport((bad,bad));r=run(("d01","d02"),t)
        self.assertEqual((r["halt"],t.calls),("invalid_mock_usage",1));self.safe(r)
    def test_local_stop_without_call_and_quoted_stop(self):
        t=oracle_mock(("d10","d12"));r=run(("d10","d12"),t)
        self.assertEqual((r["cases"][0]["status"],r["cases"][1]["status"],t.calls),("local_stop","mock_exact",1))
        self.safe(r)
    def test_stop_before_and_during_mock(self):
        stop=Event();stop.set();t=oracle_mock(("d01",))
        r=run(("d01",),t,stop=stop)
        self.assertEqual((r["halt"],t.calls),("stopped",0))
        stop.clear();t=MockNimTransport((fake_response(get_case("d01")["expected"]),),delay=.4)
        thread=Thread(target=lambda:(sleep(.04),stop.set()));thread.start()
        r=run(("d01",),t,stop=stop);thread.join()
        self.assertEqual((r["halt"],t.calls),("stopped",1));self.safe(r)
    def test_stop_after_response_discards(self):
        stop=Event();t=oracle_mock(("d01",))
        def late(*a,**kw):
            stop.set()
            return fake_response(get_case("d01")["expected"])
        with patch.object(t,"request",side_effect=late):
            r=run(("d01",),t,stop=stop)
        self.assertEqual((r["halt"],r["cases"]),("stopped",[]))
        self.safe(r)
    def test_cli_no_live_mode_and_default(self):
        cli=str(Path(__file__).resolve().parents[1]/"nim_preview.py")
        for args,status in ((["--case","d01"],"provider_disabled"),(["--mock","--case","d01"],"mock_exact")):
            p=subprocess.run([sys.executable,"-B",cli,*args],capture_output=True,text=True,timeout=5,check=True)
            r=json.loads(p.stdout);self.safe(r);self.assertEqual(r["cases"][0]["status"],status)
        p=subprocess.run([sys.executable,"-B",cli,"--live"],capture_output=True,text=True,timeout=5)
        self.assertNotEqual(p.returncode,0)
if __name__=="__main__":unittest.main()

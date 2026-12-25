"""MINI SKY 0.3 proposal-only CLI. No network, desktop, or fixture file tools."""
from argparse import ArgumentParser
import json
from preview.session import PreviewSession
from preview.mock import FIXTURE_NAMES,fixture_provider

def main(argv=None):
    p=ArgumentParser(description="MINI SKY 0.3: preview sin IA conectada y sin acciones")
    p.add_argument("utterance",help="Frase ficticia, no incluir información sensible")
    p.add_argument("--fixture",choices=FIXTURE_NAMES,help="Respuesta mock elegida explícitamente; no interpreta frase")
    p.add_argument("--context",choices=("empty","notepad_with_text"),default="empty",help="Contexto ficticio")
    args=p.parse_args(argv)
    provider=fixture_provider(args.fixture) if args.fixture else None
    session=PreviewSession()
    try:r=session.submit(args.utterance,provider,context=args.context)
    except KeyboardInterrupt:
        session.stop();r={"status":"cancelled","dispatch_count":0,"scope_issued":False,"execution_allowed":False}
    print(json.dumps(r,ensure_ascii=True))
    return 0
if __name__=="__main__":raise SystemExit(main())

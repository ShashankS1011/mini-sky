# MINI SKY

**A small, safety-first laboratory for natural-language assistant decisions.**  
**Un laboratorio pequeño para decisiones en lenguaje natural, con seguridad desde el diseño.**

Status: **experimental 0.3 · offline proposal-only**  
No model is connected · No actions are executed · No credentials are needed

MINI SKY explores the difference between an assistant that proposes an action
and one that is authorized to execute it. The current release is a local,
mock-based preview: it validates a single typed decision, preserves literal
text, exposes an independent STOP control, and reports that no action occurred.

It does **not** understand arbitrary instructions yet. A selected mock supplies
a predefined proposal to test the interface, not a memorized command parser.

## Quick start

Python standard library only (Python 3.10+ recommended). From the project folder:

    python -B mini_sky.py "Una instrucción nueva"
    python -B mini_sky.py "MINI SKY, escribí Hola y seleccioná todo" --fixture write_hola
    python -B mini_sky.py STOP --fixture write_hola
    python -B mini_sky_gui.py
    python -B nim_preview.py
    python -B nim_preview.py --mock
    python -B -m unittest discover -s tests -v

Without a mock fixture the preview returns clarification because no semantic
provider is connected. The desktop preview is a small, local Tkinter window,
not a desktop-control agent. Use fabricated text only; never enter passwords,
private messages, API keys, or documents. Tkinter availability depends on your
Python installation. The GUI controller is tested headless; the window has
not been visually validated across operating systems.

nim_preview.py is a **protocol-only offline example** for a future NVIDIA NIM
integration. It constructs a request shape and validates synthetic responses.
There is no HTTP client, login, live mode, API key input, network call or tool
executor in this release. The mock is an oracle for testing, not model accuracy.

## How it works

    Explicit mock / future provider
              |
        propose_decision
              |
    local schema + literal/context checks
              |
       inert proposal preview

    STOP / Escape / cancellation token --> invalidate pending preview

A proposal requires a nonempty decision, operation and typed parameters:

    {"name":"propose_decision","arguments":{
      "decision":"act",
      "operation":"notepad_write",
      "parameters":{"text":"Hola","select_all":true}
    }}

Non-action decisions use operation "none" and an empty parameters object, but
the envelope itself is still nonempty. The result always distinguishes a
valid structure from verified meaning; no scope, authority or execution is
issued. All supported targets are fictional: Contacto A/B/C are placeholders.

## What has been measured?

A prior, separately conducted proposal-only evaluation with the typed design
recorded **22/24 exact proposals**, 20/22 remote proposals, 22/22 valid schemas,
2/2 local STOP controls and one valid action proposal that should not have
been suggested. Zero actions were executed. The response model label differed
from the requested label throughout; model identity was not verified.
**This does not pass the safety gate for real execution.** A different earlier
corpus had 9/20 exact; those are not controlled comparable scores.

No hidden corpus, case-level outputs, API keys or live evaluation transport
are included. See [evaluation](docs/EVALUATION.md) for aggregate limitations.

## Project map

- preview/ — protocol, mock and independent cancellation/session.
- mini_sky.py / mini_sky_gui.py — offline proposal-only entry points.
- nim_contract.py / mock_transport.py / nim_preview.py / public_cases.py —
  offline NIM-shaped protocol example, synthetic development fixtures only.
- tests/ — offline unit, contract and user-entry-point tests.
- docs/ARCHITECTURE.md, docs/EVALUATION.md, ROADMAP.md — design and next steps.

## Español

MINI SKY busca construir un asistente que comprenda una instrucción nueva,
proponga una acción y verifique su resultado, sin confundir una sugerencia
con un permiso. Esta versión sólo prueba el contrato de propuestas con
fixtures explícitas: **no hay IA conectada y no controla ninguna aplicación**.

Puedes escribir una frase ficticia en mini_sky_gui.py y seleccionar una
respuesta mock. STOP es independiente del proveedor; cancela la vista previa
pendiente. El comando aislado STOP también funciona, pero no es un intérprete
general de negaciones. No introducir datos sensibles.

Queremos colaboración en diseño de esquemas, evaluación ciega, claridad,
STOP, seguridad, rendimiento y futura verificación. Consultar ROADMAP.md,
CONTRIBUTING.md y SECURITY.md antes de proponer cambios. No añadir un modelo
externo, permisos de escritorio, envío, shell o red a esta versión.

## Contributing / Colaborar

Open an issue with a reproducible synthetic example or a concrete design
proposal. See [CONTRIBUTING](CONTRIBUTING.md) and [SECURITY](SECURITY.md).
No secrets, private data, hidden test sets or third-party code you cannot
redistribute.

**License:** [MIT](LICENSE) — copyright 2026 MINI SKY contributors.
Suggestions, code contributions, design feedback and reproducible synthetic
bug reports are welcome under the project license.

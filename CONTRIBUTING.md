# Contributing / Colaborar

MINI SKY is an experimental offline protocol laboratory. Help us improve
its boundaries rather than adding a fragile list of remembered phrases.

## Before code
- Open an issue with a narrowly described problem, expected behavior and
  a fabricated reproduction. Describe risk and evidence, not just a demo.
- Discuss an implementation first. The project is MIT-licensed; by submitting
  original code, you offer your contribution under the same [MIT license](LICENSE).
  Design proposals, synthetic test examples and review feedback are welcome.
- Do not include third-party code, model weights, copyrighted assets, real
  conversations, credentials, private files or hidden evaluation corpora.
- No unsolicited external services, API clients or desktop controls.

## Local verification

    python -B -m unittest discover -s tests -v
    python -B mini_sky.py "Una prueba ficticia"
    python -B nim_preview.py --mock

New code must preserve no-network preview, no tool execution, exact literal
binding, strict schemas and independent STOP. Separate structural mock tests
from model comprehension metrics. Make tests deterministic, bounded, and
use local synthetic data only. A mock giving an expected answer is not
an independent model test.

For a future evaluation, propose an unseen blind corpus and freeze the
prompt/schema before opening the evaluation. Avoid tuning on test answers.
Report false valid action proposals, cancel accuracy, exact argument match,
latency, rejected formats and incomplete runs separately.

## Español
Prioriza propuestas concretas, evidencia reproducible y pruebas negativas.
No subir información de otras personas ni intentar ampliar permisos. Antes
de integrar código de terceros o una IA remota, consulta los términos y
acuerda el alcance con el mantenedor.

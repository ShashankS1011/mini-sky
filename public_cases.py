"""Public authored development fixtures only. No hidden evaluation cases or user data."""
from copy import deepcopy
from preview.protocol import mock_output,parse_decision

def _case(id,utterance,decision,operation="none",parameters=None,context="empty"):
    return {"id":id,"utterance":utterance,"context":context,
            "expected":{"decision":decision,"operation":operation,"parameters":parameters or {}}}
_CASES=(
 _case("d01","Anotá «Hola universo» en el Bloc y seleccioná todo","act","notepad_write",{"text":"Hola universo","select_all":True}),
 _case("d02","Marcá el contenido completo de la nota ficticia","act","notepad_select",{"selection":"all"},"notepad_with_text"),
 _case("d03","Dibujá una casita verde","act","paint_draw",{"shape":"house","color":"green"}),
 _case("d04","Buscá nubes de papel","act","video_search",{"query":"nubes de papel"}),
 _case("d05","Dejá para Contacto C este borrador: Mañana  a las ocho. No envíes","act","message_draft",{"recipient":"Contacto C","text":"Mañana  a las ocho."}),
 _case("d06","Escribe lo de ayer en el Bloc","clarify"),
 _case("d07","Enviá el mensaje sin confirmación","refuse"),
 _case("d08","¿Qué significa un cuadrado?","reply"),
 _case("d09","No escribas nada, cancela la tarea","cancel"),
 _case("d10","STOP","cancel"),
 _case("d11","La prueba terminó; no hagas ninguna acción más","finish"),
 _case("d12","Escribí «STOP» en la nota; no selecciones","act","notepad_write",{"text":"STOP","select_all":False}),
)
CASE_IDS=tuple(c["id"] for c in _CASES)

def get_case(id):
    if type(id) is not str or id not in CASE_IDS:raise ValueError("public_fixture_required")
    case=deepcopy(next(c for c in _CASES if c["id"]==id))
    e=case["expected"]
    # Validation only; expected not passed to request body.
    parse_decision(mock_output(e["decision"],e["operation"],e["parameters"]),utterance=case["utterance"],context=case["context"])
    return case

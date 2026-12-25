# Architecture

The public source contains two isolated offline entry paths.

1. **Local preview:** a caller supplies a fabricated utterance and optionally
   an explicitly selected mock result. The mock does not infer meaning.
   PreviewSession bounds requests and owns a cancellation token.
2. **Protocol mock:** a caller selects only a registered public development
   fixture. nim_contract builds a data-only named-function request shape
   and validates a synthetic chat-completion-style response. It does not
   import any HTTP client or send a request.

Both paths validate one propose_decision structure. An act proposal has a
listed fictional operation and exact typed parameters. Non-action decisions
must use operation none. Validation rejects extra authority, commands,
unknown tools, wrong types, duplicate keys and literal values not present
in the input. Contextual selection is limited to a fictitious context flag.

The independent STOP path checks explicit standalone text or an Event from
UI STOP/Escape. An in-flight preview returns no proposal after cancellation;
GUI generation rejects stale display results. No permission broker, scope
issuer, native desktop driver or filesystem tools are linked.

A future provider would need a separate trust boundary, bounded transport,
an independent verification and authorization layer, and blind evaluation.
Source here does not implement those services. Never attach an executor to
these mock results.

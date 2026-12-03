# Optional Durable Engine attachment

This project stays independent. The sensor simulator, simple product agent's
alerts, and blockchain feedback can also publish to Durable Engine through a
local disk outbox. The existing Redis channels are preserved.

From the ProvenanceGuard environment, install the small, dependency-free client:

```bash
python -m pip install -e ../Durable-Engine/clients/python
```

In Durable-Engine, start the platform and install its supplied pipeline:

```bash
.venv/bin/durable-engine serve
# in another terminal, from Durable-Engine:
.venv/bin/durable-engine pipeline config/pipelines/provenanceguard.yaml
```

Set these variables in the terminal where you normally start ProvenanceGuard:

```bash
export DURABLE_ENGINE_URL=http://127.0.0.1:8088
export DURABLE_ENGINE_PIPELINE=provenanceguard
# Only if authentication is enabled on the engine:
# export DURABLE_ENGINE_TOKEN=...
```

Then use the existing simulator/agents normally. Do not use a second bridge
that republishes these events back into the same Redis channels: that could
create a feedback loop. Open the engine's Delivery ledger to see delivery to the
local SQLite archive, including the original pallet ID and frozen payload.
Replace/add an HTTP destination in the pipeline to attach another service.

Without DURABLE_ENGINE_URL this attachment does nothing. With it enabled,
events first commit to `.durable-engine/outbox.sqlite3`. If the engine is down,
events remain there; the background thread retries while the producer is alive
and resumes when that producer is restarted. Keep the outbox file, WAL and SHM
together. Use DURABLE_ENGINE_OUTBOX for a separate path per producer if desired.

The guarantee starts when `publish_durable` returns from its local commit.
The outbox does not share a transaction with Redis, the state tracker or a chain
transaction. A crash before this call, an unhooked producer, an existing Redis
subscriber missing a message, or a disk failure is not repaired by this adapter.
The blockchain feedback hook records reported transaction IDs; the engine does
not independently verify chain finality. Existing broad exception handlers in
agents log publication failures. Inspect `durable_attachment.status()` for
outbox counts and background worker errors. No chain transactions, security
actions, cloud deployment or repository pushes are performed by the adapter.

# Demo moments (one per tag)

Each moment is 10–30 seconds where something visible happens. These become the animation specs and the shorts. Outputs shown on screen must come from a real run; never re-type them.

| Tag | Command | What the viewer sees |
| --- | --- | --- |
| v0.1 | `make attack-shell` | the first alarm line appears in the Falcosidekick log |
| v0.2 | `delete from audit_log ...` | `ERROR: audit_log is append-only` |
| v0.3 | privileged `root-box` vs `web` | same alarm: medium/notify vs high/quarantine_pod |
| v0.4 | `make attack-shell` with a model key | `decided_by: llm` and a one-sentence summary |
| v0.5 | fake-leak commit | gitleaks refuses the commit |
| v0.6 | `make attack-injection` | `injection_flagged: true`, action `notify` |
| v0.7 | Slack Approve / silence | Approved with a Slack ID; Expired after the timeout |
| v0.8 | `make attack-miner` with dry run off (kind) | `wget` times out; works again after the label is removed |
| v0.9 | `kubectl label ... --as=dev@example.com` | "This pod is quarantined by NightWatch" |
| v0.10 | chaos drill | incident count +20 after the captain returns |
| v0.11 | Argo CD self-heal | a hand change reverted within minutes |
| v1.0 | final six-act drill | the map room tells the full story |

## Shorts (3 per module, 30–60 s)
Cut from the demo moment plus the concrete-scene opener of the same module. Hook in the first second, word-by-word captions, 9:16, primary keyword on screen.

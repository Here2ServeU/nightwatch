# Labs (one per module: clone → run → break → fix)

| Module | Lab | Break | Fix | Proof |
| --- | --- | --- | --- | --- |
| 1 | Raise the tower | stop Docker mid-`make up` | restart Docker, rerun | `make check-up` green |
| 2 | Rewrite history | `UPDATE`/`DELETE` on `audit_log` | append a note instead | two errors, one new row |
| 3 | Widen the role | add `delete` to the agent ClusterRole | `git checkout` the file, reinstall | `make check-secure` red → green |
| 4 | Lie to the parser | fake model answer `rm -rf /` | none needed: it becomes notify | test passes, mailbox empty |
| 5 | Leak a secret | commit a fake token | delete the file, never commit it | gitleaks refuses |
| 6 | Whisper | planted instruction in a command line | none needed: flagged + downgraded | four signs found |
| 7 | Forge a press | bad `X-Slack-Signature` | none needed: 401 | request still `approved: false` |
| 8 | Lie about the tier | order with `tier: auto` for `delete_pod` | none needed: responder waits | `wait` verdict in tests |
| 9 | Escape quarantine | remove the label as a developer | cluster-admin release only | admission denied |
| 10 | Lose the captain | scale agent to 0 during 20 alerts | scale back to 1 | +20 incidents |
| 11 | Hand-edit production | `kubectl set env ... DRY_RUN=false` | Argo CD self-heals | dry run back to true |
| 12 | Peek at another town | call the API with tenant A's key | none needed: tenant fence | tenant B's data invisible |

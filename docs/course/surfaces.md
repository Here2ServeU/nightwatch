# Recording surfaces per section

Surfaces: Face · VS Code · Terminal · Browser · iPad board · Slack. Each section's presenter card (top of every section in `course/`) lists its surface and what must be open, logged in, zoomed or reset before recording.

| Module | Mostly | Special setup |
| --- | --- | --- |
| 1 | iPad, Terminal | fresh machine view for tool checks |
| 2 | VS Code, Terminal (psql) | at least one alert processed |
| 3 | iPad, VS Code, Terminal | privileged demo pod only in `playground` |
| 4 | VS Code, Terminal | model key set off camera, or Ollama running |
| 5 | VS Code, Browser (GitHub Actions) | pre-commit installed; a green CI run and a release to show |
| 6 | VS Code, Terminal | `make demo` before the injection demo |
| 7 | Browser (Slack API), Slack, Terminal | tunnel open; approval timeout 120 s |
| 8 | Terminal (two tabs) | kind only for the dry-run-off demo |
| 9 | Terminal, Browser (dashboard) | watchtowers raised 10 min before recording |
| 10 | Terminal | nats-box image pulled in advance |
| 11 | Terminal, Browser (billing) | clusters pre-created or recorded from captured sessions; budget alerts set |
| 12 | Terminal, Browser, Slack | two practice tenants; a v1.0.0 release to verify |

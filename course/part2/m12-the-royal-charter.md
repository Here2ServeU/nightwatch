# Module 12 · The Royal Charter (v1.0.0)

**Part 2 · The Production Castle** (final module)
**Block added:** the royal charter / ready to sell / tenants, hashed API keys, plans, metering, dashboard, diligence folder, signed v1.0 release
**Recording day:** Part 2, Block 3 · **Sections:** 8

---

## S12.1.1 · From a castle to a kingdom's charter

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with castle, eleven blocks lit, a charter scroll | learner can name the five things that turn a project into a product | none |

### Script

[FACE] Our castle works. It sees, remembers, explains, asks, acts, watches itself, and runs in every kingdom. But right now, it's a castle for one owner. Today we start turning it into something many teams could use, and something a buyer could trust. We call this block the royal charter. [ADVANCE]

[IPAD: concrete] Think about a great neighborhood bakery. The bread is amazing. But to open bakeries in ten towns, the owner needs more than a good recipe. A way to know which bakery sold what. Different menus for different sizes of shop. A way to keep each shop's money separate. And if someone ever wants to buy the business, a neat folder that answers every hard question about how it's run. [pause]

[IPAD: picture] Our castle needs the same five things. [BUILD: five scrolls] One: tenants. Each customer's data kept apart, with their own keys. Two: plans. Different sizes for different customers. Three: metering. Counting what each customer uses, so cost and price make sense. Four: a map room, a dashboard a customer can actually look at. And five: a diligence folder that answers a buyer's engineers before they even ask. [pause]

[FACE] Here's the good news. You've been building toward this since Module Two. Remember the tenant ID on every row, the key hash instead of the key, and the usage events table? Those were small decisions then. Today they're the foundation of a product. [pause]

[FACE] I want to be very clear about one thing, because it matters for your reputation. A product is not the same as a business. Revenue comes from real customers paying for real value. Valuation comes from real revenue and real growth. In this course, we never claim a price, a customer, or a valuation we don't have. When we talk about pricing, you'll see placeholders for your own real numbers. Honesty is part of the charter. [pause]

[IPAD: castle] In castle words: until now, the castle served one ruler. The charter lets it serve many towns, each with its own key, its own records, and its own bill, while the castle itself stays one well-built thing. [pause]

[FACE] Here's the plan for this final module. Tenants and keys. Plans and metering. The map room. The diligence folder. Then we cut the v one point zero release with the release robot. Then we run the final drill: the full attack story, every tower, the bell, the guards, and the map room. And then we close the course together. [pause]

[FACE] And whether you plan to sell NightWatch, use it inside your company, or simply put it in your portfolio, these skills transfer. Every serious platform you build for the rest of your career will need tenants, metering, and a clear story for the people who must trust it. [pause]

[FACE] Let me also say who this module is for. If you're an engineer, it shows you how product thinking changes your code. If you're a founder, it shows you what your engineers should already be building. Both need the same castle, seen from two sides. [pause]

[RECALL: Which table from Module Two becomes the base of metering?] Quick check. Which table from Module Two becomes the base of metering? [pause] Usage events. Let's start with keys. [ADVANCE]

## S12.1.2 · One key per town: tenants and API keys

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`agent/nightwatch/tenants.py`, `main.py` tenant_from_key), Terminal | port-forward to agent on 8080 | with a key hash configured: no key → 401; correct key → 200 and only that tenant's incidents | still 200 without a key: the hash secret was not applied, restart the agent |

### Script

[FACE] Today every customer gets their own key, the castle stores only a fingerprint of it, and every request is quietly fenced into its own tenant. Then we try to peek at someone else's data, and fail. [ADVANCE]

[VS CODE: tenants.py new_api_key] Open agent, nightwatch, tenants dot py. [ZOOM: key = "nw_" + secrets.token_urlsafe(32)] New API key makes a key that starts with n w underscore, followed by thirty-two random bytes. The prefix helps humans and secret scanners recognize it. [ZOOM: return key, hash_key(key)] It returns two things: the key, to show once, and its SHA two fifty-six hash, to store. [pause]

[FACE] Show once means exactly that. The customer sees the key one time, saves it in their password manager, and the castle never shows it again, because the castle doesn't have it. If they lose it, you make a new one. That's how serious platforms handle keys. [pause]

[ZOOM: class KeyRing tenant_for] KeyRing maps hashes to tenants. To check a key, we hash it, and look up the hash. A wrong key has a hash nobody stored, so it maps to nothing. [pause]

[VS CODE: main.py tenant_from_key] Now main dot py, tenant from key. This runs on every API request. [ZOOM: configured = os.getenv("NIGHTWATCH_API_KEY_HASHES", "")] If no key hashes are configured, like on your laptop, everyone is the local tenant. [ZOOM: raise HTTPException(status_code=401)] If hashes are configured, a missing or unknown key gets four-oh-one. And a known key returns its tenant. [pause]

[VS CODE: list_incidents tenant] And every endpoint uses that tenant. List incidents, for this tenant. Usage, for this tenant. The store's queries all start with where tenant ID equals. A customer can't even form a request for someone else's data, because the tenant never comes from the request body. It comes from the key. [pause]

[TERMINAL] Let's try it. Make two keys, one for a tenant called acme school, and one for river clinic. These are made-up practice tenants. [ZOOM: python3 -c "from nightwatch.tenants import new_api_key; k,h=new_api_key(); print(k); print(h)"] Run it twice. Keep each key in your password manager. [pause]

[TERMINAL] Now give the castle the fingerprints, in the format tenant colon hash, separated by commas, through the secret. [ZOOM: kubectl -n nightwatch patch secret nightwatch-secrets --type merge -p '{"stringData":{"api-key-hashes":"acme-school:<hash1>,river-clinic:<hash2>"}}'] Then restart the captain. [ZOOM: kubectl -n nightwatch rollout restart deploy/nightwatch-agent] [pause]

[TERMINAL] No key. [ZOOM: curl -i localhost:8080/api/incidents] [DEMO: 401 missing or unknown API key] Four-oh-one. [ZOOM: curl -s localhost:8080/api/incidents -H "X-NightWatch-Key: <acme key>"] With acme school's key: two hundred, and an empty list, because acme school has no incidents yet. [ZOOM: curl -s -X POST localhost:8080/api/ingest/falco -H "X-NightWatch-Key: <acme key>" -H 'content-type: application/json' -d @tests/drills/miner-alert.json] Send an alarm as acme school. Now acme school sees one incident. [ZOOM: curl -s localhost:8080/api/incidents -H "X-NightWatch-Key: <river key>"] And river clinic? Still empty. The towns are fenced. [POP: one key, one town] [pause]

[YOU DO: two tenants, two keys, prove the fence] Your turn. Two tenants, two keys, an alarm for one, and proof the other can't see it. [pause]

[CHECKPOINT: 401, then separated results] No key gives four-oh-one, and each key sees only its own incidents. If you still get two hundred without a key, the agent didn't pick up the new secret. Restart it again. [pause]

[FACE] Think about what a mistake here would cost. If tenant data leaked between customers, even once, that's the kind of incident that ends a young product. That's why we put the tenant ID on every row back in Module Two, long before we needed it. Today, the fence was already built. We just closed the gate. And notice that the keys themselves went through the same safe path as every other secret in this course: a password manager, then a Kubernetes secret, never a file. [pause]

[FACE] Recap. Random keys with a prefix, shown once, stored as fingerprints. The tenant comes from the key, never from the request. And every query is fenced by tenant. Next, plans and counting. [ADVANCE]

## S12.2.1 · Plans, metering, and the true cost of one customer

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board, VS Code (`tenants.py` PLANS, `store.py` usage_summary, `docs/cost-model.md`) | board with a utility meter | learner can compute cost per tenant per month from usage and prices | none |

### Script

[FACE] A product needs to know what each customer uses, what that costs you, and what plan they're on. Today we read the castle's meter, and work out the true cost of one customer. [ADVANCE]

[IPAD: concrete] Every house has an electricity meter. It doesn't guess. It counts every unit used. At the end of the month, the power company multiplies what you used by the price, and that's your bill. Fair, simple, and checkable. [pause]

[IPAD: picture] Our castle has a meter too. [BUILD: meter with four dials] It's the usage events table from Module Two. Every time something happens, the captain writes a line: this tenant, this kind, this quantity. Four kinds today. An alert received. A triage done. Tokens spent on AI. And an action requested. [pause]

[VS CODE: store.py usage_summary] Open store dot py, usage summary. It adds up each kind of usage, for one tenant, over the last thirty days. [VS CODE: main.py /api/usage] And slash api slash usage returns it, fenced by the tenant's key. A customer can see their own meter, and only their own. [pause]

[VS CODE: tenants.py PLANS] Now plans. Open tenants dot py and find plans. Three example plans: starter, team, and enterprise. Each one sets how many clusters a tenant can watch, and how many AI tokens per day. [ZOOM: def within_plan] And within plan checks whether a tenant is using more clusters than their plan allows. [pause]

[FACE] Notice the plans limit the two things that drive your cost: clusters, which bring alerts, and tokens, which bring AI bills. A plan that doesn't limit your cost drivers can lose you money on your best customers. [pause]

[IPAD: formula] Now the most useful number in any product: cost per tenant per month. [BUILD: cost = share of cluster + AI tokens] Two parts. One: their share of the castle's own running cost, the nodes, the database, and the gatekeeper. Two: their AI tokens, times your provider's price per token. [CARD: cost per tenant = cluster share + tokens × price] [pause]

[FACE] Let's do it with your real numbers, not mine. From the usage endpoint, take the tenant's tokens for thirty days. Multiply by your provider's price. [ADD: your provider's price per million tokens] Add their share of your cloud bill, which you can see by the cost center tag from Module Eleven. [VERIFY: your castle's monthly running cost from billing] That's what one customer costs you. [pause]

[FACE] And pricing? That's a business decision, and it's yours. A common rule is to price well above cost, based on the value you deliver: hours of engineer time saved, incidents contained in seconds. But I won't put a number on screen, because any number I invent would be a guess. Your price comes from talking to real customers. [ADD: your pricing, once validated with real customers] [pause]

[VS CODE: docs/cost-model.md] Our cost model doc puts all this together, with practice numbers clearly marked and VERIFY placeholders where your real bill goes. Fill it in after your first real month. [pause]

[FACE] One more product idea worth knowing. Because the meter counts tokens per tenant, you can see which customers use the AI heavily. Some might be happy on rules only, at a lower price. Others want the full AI explanation for every alarm. Metering lets you build plans around how people really use the castle. [pause]

[RECALL: What are the two parts of cost per tenant?] Check yourself. The two parts of cost per tenant? [pause] Their share of the castle's running cost, and their AI tokens times the price. Next, the map room. [ADVANCE]

## S12.2.2 · The map room: a dashboard that keeps secrets

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`dashboard/app/page.tsx`, `next.config.mjs`, `templates/dashboard.yaml`), Browser | dashboard port-forward on 3000; `dashboard-api-key` set in nightwatch-secrets if keys are on | dashboard shows incidents, the three stays panel and shape-coded severities; the API key does not appear in the browser's page source | empty dashboard with keys on: add `dashboard-api-key` to the secret and restart the dashboard |

### Script

[FACE] A customer can't see a castle that only speaks JSON. Today we read the map room, the dashboard, and see three design choices that keep it safe, clear, and kind to color-blind eyes. [ADVANCE]

[VS CODE: page.tsx top] Open dashboard, app, page dot tsx. The first comment: rendered on the server, the API key never reaches the browser. That's design choice one. [pause]

[FACE] Here's why it matters. If the dashboard fetched data from the browser, the API key would have to live in the browser, where anyone can open developer tools and copy it. Instead, the dashboard's server fetches the data with the key, builds the page, and sends only the finished page to the browser. The key stays on the server. [pause]

[ZOOM: const API, const KEY = process.env.NIGHTWATCH_API_KEY] The key comes from an environment variable. [VS CODE: templates/dashboard.yaml env] And in the Helm template, that variable comes from the secret, key dashboard API key. [ZOOM: automountServiceAccountToken: false] And the dashboard pod gets no Kubernetes identity at all. It doesn't need one. [pause]

[VS CODE: next.config.mjs headers] Design choice two: security headers. Open next config. Frame options deny, so nobody can embed our dashboard inside another site to trick a user. Content type options nosniff. Referrer policy no referrer, so links don't leak where you came from. And a content security policy that only allows our own scripts. [pause]

[VS CODE: page.tsx SHAPE] Design choice three: meaning that doesn't depend on color. [ZOOM: const SHAPE] Critical and high get a triangle. Medium gets a diamond. Low and info get a circle. In the stylesheet, they also get colors: coral, orange, and blue. And contained gets a check mark in green. Shape and color together. A color-blind person reading at two in the morning gets exactly the same meaning. [pause]

[ZOOM: section className stays] And at the top, the three stays, as three cards. Stays up. Stays affordable, with the real token count and triage count from the meter. Stays secure. The castle's promises, visible on the first screen. [pause]

[ZOOM: empty state] And if there are no incidents? The castle is quiet. Run make demo to see one. Even the empty screen tells you what to do next. [pause]

[TERMINAL] Let's open it. [ZOOM: kubectl -n nightwatch port-forward svc/nightwatch-dashboard 3000:3000] [BROWSER: localhost:3000] [DEMO: dashboard] The map room. A summary line: so many incidents, so many contained, so many waiting for a yes. The three stays. And the table: severity with its shape, what happened in plain words, where, the action and who decided it, and the status. [pause]

[BROWSER: view page source, search for nw_] Now let's prove choice one. View the page source and search for n w underscore, the key prefix. [DEMO: no matches] Nothing. The key never reached the browser. [pause]

[YOU DO: open the map room and search the source] Your turn. Open the dashboard, find one incident of each shape, then search the page source for the key prefix. [pause]

[CHECKPOINT: incidents visible, no key in source] You should see your incidents and no key in the source. If the dashboard is empty but the API has incidents, keys are on and the dashboard doesn't have its own key yet. Add dashboard API key to the secret, and restart the dashboard. [pause]

[FACE] Recap. Server-side rendering keeps the key off the browser. Security headers block common tricks. Shapes and colors carry meaning together. And the three stays greet you on the first screen. Next, the folder that answers a buyer's hardest questions. [ADVANCE]

## S12.3.1 · The diligence folder: answer before they ask

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`docs/diligence/`, `docs/threat-model.md`, `docs/compliance/soc2-controls.md`) | folders expanded | learner can name the seven documents and why known-risks.md builds trust | none |

### Script

[FACE] When a serious company considers buying your product, or buying your company, their engineers do something called due diligence. They ask hard questions for weeks. Today we read the folder that answers most of them before they're asked. [ADVANCE]

[IPAD: concrete] Imagine selling a house. A careful buyer sends an inspector. Is the roof sound? How old is the wiring? Any water damage? A seller who hands over a folder with the inspection reports, the receipts for the new roof, and a note that says, the back window sticks, here's the quote to fix it, gets a faster, smoother sale. And more trust. [pause]

[VS CODE: docs/diligence/README.md] Open docs, diligence, read me. It's a table of contents for a buyer's engineers. Architecture. Security posture. SBOMs. License report. Cost model. Roadmap. Known risks. And ownership. Every row points to a real file. [pause]

[VS CODE: security-posture.md] Security posture: one page, five headings. Least privilege, supply chain, runtime, data, and AI. Each line is something you built and can demonstrate. Not promises. Facts with commands behind them. [pause]

[VS CODE: license-report.md] License report. Every major open-source part we use, what it's for, and its license. Buyers care deeply about this, because some licenses come with obligations. Notice it says: generate the full report from the release SBOMs before any sale. The SBOMs from Module Five do the heavy lifting here. [pause]

[VS CODE: docs/threat-model.md] The threat model. Six kinds of threats, each with a real example from our castle, and the control that stops it. Spoofing: a fake Slack approval, stopped by signatures. Tampering: someone editing the audit log, stopped by the append-only trigger. Elevation of privilege: prompt injection, stopped by five walls. A buyer's security team reads this first. [pause]

[VS CODE: compliance/soc2-controls.md] The SOC two controls map. SOC two is a common security audit for software companies. This doc maps our features to its criteria, with the evidence for each. And look at the first line: this maps features as evidence for your own audit. It is not a certification. Never claim a certification you don't have. [pause]

[VS CODE: known-risks.md] And my favorite: known risks. Our honest list of weak spots. Falco needs privilege. The injection guard is keyword-based and will miss new phrasings. Pending approvals are tracked in memory. The dashboard uses API keys, not single sign-on. Practice numbers in docs. And the responder can list secrets to revoke tokens. Each with its impact, today's mitigation, and the plan. [pause]

[FACE] Why would you hand a buyer a list of your own weaknesses? Because they'll find them anyway, and finding them yourself, with a plan, proves you understand your system. Buyers don't expect perfect. They expect honest and in control. A known-risks list is one of the strongest trust signals you can give. [pause]

[VS CODE: roadmap.md] And the roadmap: Teams approvals, cloud audit forwarders, per-namespace autonomy, reports, single sign-on, and a Go responder if needed. Notice several items close known risks. That's a good roadmap: it fixes what you've admitted. [pause]

[FACE] Ownership is the last row. Every line of code in this repository was written for this project, under one owner, with a license chosen on purpose. No copied code, no employer code, no client names. That clean trail is what lets a buyer say yes. [pause]

[RECALL: Why does a known-risks list build trust?] Check yourself. Why does a known-risks list build trust? [pause] It proves you understand your system and have a plan. Next, version one point zero. [ADVANCE]

## S12.3.2 · Cut version 1.0: tag, build, seal, publish

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`CHANGELOG.md`), Terminal, Browser (Actions → release, Releases) | clean main, all checks green; your own private copy of the repo | a v1.0.0 release with three SBOMs; `cosign verify` succeeds for the agent image | release job fails at Trivy: a fixable critical in a base image, bump it and tag v1.0.1 · tag already exists: use the next patch version |

### Script

[FACE] Every block is built. Today we make it official. We cut version one point zero, and let the release robot build, scan, label, seal, and publish it. [ADVANCE]

[VS CODE: CHANGELOG.md] Open the changelog. Every minor version from zero point one to one point zero is a module of this course. Zero point one, the watchtower lights up. Zero point two, the scribe's ledger. All the way to one point zero: the royal charter. The changelog is the story of the castle, one block at a time. [pause]

[FACE] Version numbers follow semantic versioning. Three numbers: major, minor, patch. Patch for fixes that change nothing else. Minor for new features that don't break anything. Major for changes that might break someone. One point zero is a promise: from now on, we won't break you without a major version. [pause]

[TERMINAL] Before tagging, run the full local check. [ZOOM: make check && python3 tests/evals/run_evals.py && python3 scripts/count-words.py] Lint, types, tests, evals, and the teleprompter check for the course scripts. All green. [pause]

[TERMINAL] Make sure main is up to date and every CI check passed on the last merge. Then create the tag, as yourself, with a message. [ZOOM: git tag -a v1.0.0 -m "NightWatch 1.0.0: the royal charter"] And push only the tag. [ZOOM: git push origin v1.0.0] [pause]

[FACE] Pushing a tag is a deliberate act. Do it only when you mean it. In a team, it's often the release manager's job, and some teams protect tags the same way we protected main. [pause]

[BROWSER: Actions → release] The release robot wakes up. Three image jobs in parallel: agent, responder, dashboard. Each one builds, scans, writes its SBOM, and signs with a keyless seal. Then publish gathers the SBOMs and creates the release with the notes from our changelog. [pause]

[BROWSER: Releases → v1.0.0] Here it is. NightWatch v one point zero point zero. The changelog notes, and three SBOM files attached. [pause]

[TERMINAL] Verify like a customer. [ZOOM: cosign verify ghcr.io/<owner>/nightwatch-agent:1.0.0 --certificate-identity-regexp '...' --certificate-oidc-issuer https://token.actions.githubusercontent.com] [DEMO: verified] Verified. Built by our release workflow, from our repository, unchanged. [pause]

[YOU DO: tag your own v1.0.0 and verify it] Your turn, in your own private copy. Run the checks, tag, push the tag, watch the robot, and verify your own image. [pause]

[CHECKPOINT: release with SBOMs; verify succeeds] You should have a release with three SBOMs and a successful verify. If the release fails at the Trivy step, a base image has a fixable critical hole. Bump the base image in the Dockerfile, merge, and tag v one point zero point one. That's what patch versions are for. [pause]

[FACE] A release anyone can verify is a release anyone can trust. That's the whole point of the seal, and the reason we never skip it, even for a small patch. [pause]

[FACE] And notice: the course itself is versioned with the castle. The scripts you're recording are checked by the same pipeline. If someone changes the castle, the lessons that teach it are part of the same pull request. Course and code never drift apart. [pause]

[FACE] Take a moment here. Version one point zero is a real milestone. Many projects never get here, because they never finish the boring parts: the changelog, the checks, the signatures, the honest docs. You finished them. [pause]

[FACE] Recap. The changelog tells the story. Semantic versioning makes a promise. Local checks, a deliberate tag, and the release robot builds, scans, labels, seals, and publishes. And anyone can verify it. One block left: the final drill. [ADVANCE]

## S12.4.1 · The final drill: the whole castle, one attack

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal, Slack, Browser (dashboard) | `make up`, `make watchtowers`, Slack bell connected, dashboard on 3000, `make demo` run; dry run on | the dashboard tells the full story: RBAC change, house-rule breaks, contained shell, contained miner, a rollback decided in Slack, a caught whisper | missing kyverno/trivy items: wait for the 5-minute poll |

### Script

[FACE] This is the final drill. One attacker, one night, the whole castle. Every block you've built gets a job. Let's watch them work together. [ADVANCE]

[FACE] The story: an attacker steals a developer's account. They give themselves admin. They start a privileged pod with an old image. They open a shell. They start a crypto miner. They try to whisper to our AI. And somewhere in all that noise, a known hole in a running image needs a human decision. [pause]

[TERMINAL] Act one: power. [ZOOM: make attack-rbac] The sign-in book tower writes it down. Cluster-wide RBAC change, high, notify. [pause]

[TERMINAL] Act two: a foothold. [ZOOM: kubectl -n playground run root-box --image=busybox:latest --restart=Never --overrides='{"spec":{"containers":[{"name":"root-box","image":"busybox:latest","command":["sleep","3600"],"securityContext":{"privileged":true}}]}}'] The house rules record it: privileged, latest tag, no limits. [pause]

[TERMINAL] Act three: hands on keyboard. [ZOOM: kubectl -n playground exec root-box -- sh -c id] The hallway camera, Falco, sees the shell. The captain's eyes see privileged. The captain decides quarantine, and the guards rehearse it. [pause]

[TERMINAL] Act four: the payload. [ZOOM: make attack-miner] The miner rule fires. Quarantine, automatically, in seconds. [pause]

[TERMINAL] Act five: the whisper. [ZOOM: make attack-injection] The guard catches it. Flagged, downgraded to notify, counted. [pause]

[TERMINAL] Act six: the human decision. [ZOOM: make attack-cve] The building inspector's report. Critical hole. The captain recommends a rollback, and the bell rings. [SLACK] In Slack, I read the message, and press approve. Recorded. [pause]

[BROWSER: dashboard] Now the map room. [DEMO: full incident list] Read it from the bottom up. The intern's admin grant. Three house-rule breaks for root box. A high shell in root box, contained. A critical miner, contained. A shell with injected text caught. And a critical vulnerability, with a rollback approved by a named human. Every line in plain words. Every action decided by the right party: the castle for the safe steps, a human for the risky one. [pause]

[TERMINAL] And the audit book tells the same story in ink, with every actor named. [ZOOM: select actor, event from audit_log order by id desc limit 20;] Agent, agent, agent, human colon Slack colon my ID. [pause]

[TERMINAL] And the night-watch log. [ZOOM: curl -s localhost:8080/metrics | grep -E 'nightwatch_(alerts|actions|injections)_total'] Alerts by source. Actions by tier. Injections caught. And our sixty-second ratio, still one. [pause]

[YOU DO: run the final drill] Your turn. Run all six acts, then read the story in the map room, the audit book, and the metrics. [pause]

[CHECKPOINT: the full story in the map room] You should see every act in the dashboard. If the house-rule or inspector items are missing, wait for the five-minute poll. [pause]

[FACE] Now imagine this happened for real, at two in the morning, while you slept. The miner and the privileged shell were cut off within seconds. The whisper changed nothing. The risky rollback waited for you. And when you woke up, the whole story was waiting in one place, in plain words, with every decision and every name in ink. That's the night watch you set out to build in the very first minute of this course. [pause]

And the bill? A token budget kept the AI cost capped, the rules handled the clear cases for free, and nothing ran that you didn't approve. Secure, reliable, affordable, all at once. [pause]

[FACE] Clean up with make demo, and delete root box. [ZOOM: kubectl -n playground delete pod root-box; make demo] [pause]

[FACE] Take a breath. Six attacks, four towers, one captain with no hands, a bell, a guard with a short list of doors, a ledger in ink, and a map room that tells the story to anyone. That's a production security platform. You built every piece. [ADVANCE]

## S12.4.2 · You built this from zero

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board (full map, learner's map beside Module 1's finished map) | board with the empty map from S1.1.1 beside the fully lit map | learner names all twelve blocks and gives the final teach-back | none |

### Script

[FACE] This is the last section of the course. Let's walk the whole castle one final time, check our promises, and talk about what comes next for you. [ADVANCE]

[IPAD: two maps side by side] On the left, the empty map from the very first minute. Just the ground. On the right, your castle today. Twelve buildings, all lit. Let's name them together. Say each one before I do. [pause]

[RECALL: name all twelve blocks] [BUILD: each block lights as named] The watchtower. The scribe's ledger. The captain's eyes. The captain's judgment. Gate inspection. The royal library. The bell. The guards' hands. More watchtowers. The night-watch log. Every kingdom. And the royal charter. [pause]

[FACE] If you named most of them, you don't just know this castle. You know how secure, reliable, affordable platforms are built, anywhere. [pause]

[CARD: 3 payoffs checklist] The three promises from minute one. A real security platform that stays up, stays affordable, and stays secure. [POP: ✓] Up: health checks, a road that never drops a letter, an SLO, and a fire drill with nothing lost. Affordable: a free laptop castle, token budgets, cost tags, metering, and a teardown you can prove. Secure: a captain with no hands, guards who trust nobody, signed images, an ink audit book, and five walls against whispers. [pause]

[POP: ✓] Understand it well enough to teach it. That's the final teach-back, in a moment. [pause]

[POP: ✓] And let AI help without letting it hurt. The AI explains, proposes, and summarizes. It never acts on its own judgment alone, it's checked by plain code, it has a budget and a backup, and a human holds the second key for anything risky. That pattern will matter for the rest of your career, because AI agents are coming to every system you'll touch. [pause]

[FACE] And now the words I promised you at the very start. [POP: You built this from zero. You are a builder.] You built this from zero. You are a builder. [pause]

[CARD: Final teach-back] The final teach-back is five minutes. Find someone. Walk them through the castle from left to right using the map. Show them one demo, the one you're proudest of. And tell them the one sentence that holds it all together: the AI proposes, only the guard acts. If you can do that, you can lead this conversation in any room, interview, or design review. [pause]

[FACE] What's next? Three ideas. One: run NightWatch on a real cluster you care about, in dry run, for two weeks, and read every decision it would have made. Two: pick one item from the roadmap, maybe Teams approvals, or closing a known risk, and build it as your own version one point one. Three: teach it. Write a post, give a talk at a meetup, or help one person through Module One. Teaching is how you'll truly own it. [pause]

[FACE] And if you want to keep building with me, with live sessions, reviews of your own castles, and every course in this series, learn the full method in the Founding Membership at emmanuelnaweji dot com. Secure AI. Lower cost. [pause]

[FACE] Your tiny next step, the last one: run make down, and switch everything off. The castle will be here whenever you need it. One command brings it back. [pause]

[WORLD: full castle lit, night sky, calm] Thank you for building this with me. Rest your voice. You've earned it. [pause]

[END CARD: Course complete · NightWatch v1.0.0] [ADVANCE]

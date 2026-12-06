# Module 2 · The Scribe's Ledger (v0.2.0)

**Part 1 · The Night Watch on Your Laptop**
**Block added:** the scribe's ledger / it remembers every alarm / PostgreSQL incidents + append-only audit log + tenant ID
**Recording day:** Part 1, Block 1 · **Sections:** 8

---

## S2.1.1 · Why a castle needs a memory

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board showing the Module 1 castle with ground and watchtower lit | learner can name three questions an incident record must answer | none |

### Script

[FACE] Last module, our watchtower shouted its first alarm. But here is a hard question. If that alarm happened at two in the morning, how would you know about it at nine? Right now, you would not. Today we give the castle a memory. [ADVANCE]

[IPAD: concrete] Think about a ship's captain hundreds of years ago. Every few hours, someone writes in the logbook. The time. The weather. What they saw on the horizon. Who was on watch. If anything goes wrong, the logbook tells the story. And nobody tears pages out. Ever. [pause]

[IPAD: picture] Our castle gets the same thing. We call it the scribe's ledger. [BUILD: book next to captain] Every alarm that arrives becomes an entry. We call that entry an incident. And every important thing the castle does about that incident gets written in a second book, the audit log. [pause]

So we have two books. [BUILD: two books] The incident book says what happened. The audit book says who did what about it, and when. Keep those two apart in your mind. They answer different questions. [pause]

[FACE] What questions should an incident answer? Let's think like a tired engineer reading it the next morning. [POP: What? Where? How bad?] What happened. Where did it happen. And how bad is it. Then later: what did we decide, and what did we do. If an incident record cannot answer those, it is just noise. [pause]

[IPAD] So our incident will carry the alarm itself, with the rule, the pod, the namespace, and the severity. It will carry a status: open, contained, waiting for approval, resolved, or dismissed. And it will carry two timestamps: when it was created, and when it last changed. Later modules will add more: what the captain saw, and what the captain thinks. [pause]

[FACE] Now, why a real database? Why not just print alarms to a log file? Three reasons. One: we need to search. Show me every critical incident this week. A log file makes that painful. Two: we need to survive restarts. If the agent restarts, its memory in RAM is gone, but a database remembers. Three: we are building a product. Many customers will share one NightWatch someday, and we need to keep each customer's data apart. A database does that well. [pause]

[IPAD: real] The database we use is PostgreSQL. It is free, it is boring in the best way, and every cloud sells a managed version of it. Amazon RDS. Google Cloud SQL. Azure Database for PostgreSQL. So what you learn on your laptop works the same in all three. [pause]

[FACE] And there is one word I want to introduce today, because it changes everything later. [POP: tenant] Tenant. A tenant is one customer. One company, one team, or one school. Every row in our database carries a tenant ID, starting from the very first table. Even though today, you are the only tenant. [pause]

Why bother now? Because adding tenants later means rewriting a live database full of real data, with customers waiting. Adding it now costs one column. Principal engineers pay the small cost early. [pause]

[RECALL: Which book answers who did what: incidents or audit?] Quick check before we open the code. Which book tells us who did what: the incident book or the audit book? [pause] The audit book. Now let's see what an incident looks like in real code. [ADVANCE]

## S2.1.2 · The shape of an incident, in code

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`agent/nightwatch/models.py`, `sources/falco.py`), Terminal | both files open side by side; venv active in `agent/` | `pytest tests/test_sources.py` shows all passed | ModuleNotFoundError: run `pip install -e ".[dev]"` inside `agent/` · wrong folder: `cd agent` first |

### Script

[FACE] Now we open the code and meet the shapes our castle agrees on. Every part of NightWatch speaks this same language, so this file is worth reading slowly. [ADVANCE]

[VS CODE: models.py] Open agent, nightwatch, models dot py. At the top you see Severity. Five levels: info, low, medium, high, critical. Below it, Source. Four watchtowers: falco, audit, trivy, and kyverno. Today we only use falco, but the shape is ready for all four. [pause]

[ZOOM: class Alert] Now the Alert. This is one alarm, cleaned up. It has an ID, a tenant ID, the cluster name, the source, the rule, a severity, a message, and then optional fields: namespace, pod, container, node, image, and user. At the bottom, raw, which keeps the original alarm exactly as it arrived, and observed at, the time we got it. [pause]

Why keep raw? Because one day you will want to know exactly what the watchtower said, word for word. Cleaning data is useful. Throwing data away is risky. [pause]

[ZOOM: class Incident] Scroll down to Incident. It has its own ID, the tenant, the cluster, and the alert inside it. Then enrichment and triage, which are empty for now. We fill them in Modules Three and Four. Then injection flagged, which we'll meet in Module Six. Then status, created at, and updated at. [pause]

[FACE] Notice something. These are pydantic models. Pydantic checks every field. If someone hands us a severity called super bad, pydantic refuses it. That sounds small, but it is a security habit. We never trust the shape of data that comes from outside. We check it at the door. [pause]

[VS CODE: sources/falco.py] Now open sources, falco dot py. This is the translator between Falco's language and ours. Falco says priority, with words like Critical, Warning, and Notice. [ZOOM: PRIORITY_TO_SEVERITY] This dictionary turns those into our five levels. [pause]

[ZOOM: if severity == Severity.INFO] And here's a decision: if the severity is just info, we return None. No incident. Why? Because a security tool that raises an incident for every tiny thing trains people to ignore it. Fewer, better alarms. [pause]

[ZOOM: return Alert] Then we build the Alert. Namespace from k8s dot ns dot name. Pod from k8s dot pod dot name. The image from the repository and the tag. And we clip the message to two thousand characters, so one giant alarm cannot flood our memory. [pause]

[TERMINAL] Let's prove this translator works. Move into the agent folder and run the tests for sources. [ZOOM: python -m pytest tests/test_sources.py -q] python dash m pytest, tests slash test sources, dash q. [DEMO: passed] All green. [pause]

[VS CODE: tests/test_sources.py] Open that test file. Look at test falco shell becomes alert. We feed it a real-looking Falco alarm, and we check that the pod, namespace, image, and severity come out right. And test falco debug is ignored proves the quiet-alarm rule works. Tests are how we write down our promises. [pause]

[YOU DO: run the source tests] Your turn. Run them, and then read one test out loud. [pause]

[CHECKPOINT: tests passed] Your screen should say passed. If Python says module not found, you have not installed the agent package yet. Inside the agent folder, run pip install dash e, dot, with dev in brackets. If it still fails, make sure you are inside the agent folder, not the top of the repository. [pause]

[FACE] Recap. An Alert is one clean alarm. An Incident wraps the alarm with a status and room to grow. And our translator turns Falco's words into ours, and drops the noise. Next, we give these shapes a home that survives restarts. [ADVANCE]

## S2.2.1 · PostgreSQL and the tenant in every row

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| iPad board, VS Code (`agent/migrations/001_init.sql`) | board with a card-catalog sketch; SQL file open | learner can point to tenant_id in four tables | none |

### Script

[FACE] Our shapes need a home that does not forget. That home is PostgreSQL. Today we read the plan for that home, table by table, and find the tenant in every row. [ADVANCE]

[IPAD: concrete] Picture an old library card catalog. A wooden cabinet full of small drawers. Each drawer holds one kind of card. Authors in one drawer. Titles in another. Every card has the same boxes printed on it, so a librarian can find anything fast. [pause]

[IPAD: picture] A database table is one drawer. [BUILD: drawers labeled tenants, clusters, incidents, audit_log, usage_events, api_keys, runbook_chunks] Each row is one card. Each column is one printed box on the card. And the plan that says which drawers exist and which boxes each card has is called a schema. [pause]

[VS CODE: 001_init.sql] Here is our schema. Open agent, migrations, zero zero one init dot sql. A migration is just a script that builds or changes the schema. We number them, so they always run in order. [pause]

[ZOOM: CREATE TABLE tenants] The first drawer is tenants. An ID, a name, a plan, and when it was created. [ZOOM: CREATE TABLE clusters] The second is clusters, and look: tenant ID is the very first column, and the key is the pair, tenant and cluster name. One cluster always belongs to exactly one tenant. [pause]

[ZOOM: CREATE TABLE incidents] Now incidents. ID, tenant ID, cluster, status, severity, rule, and a column called body, of type JSONB. JSONB lets us store the whole incident shape we saw in models dot py, while still searching by the columns we care about most. [ZOOM: CREATE INDEX incidents_tenant_created] And this index makes one question very fast: show me this tenant's newest incidents. That's the exact question our dashboard asks. [pause]

[FACE] Let me count with you. [POP: tenant_id ×6] Tenants, clusters, API keys, incidents, audit log, usage events. The tenant appears in all of them. On your laptop you are the only tenant, called local. You'll see that at the very bottom of this file: insert into tenants, local, Local castle. [pause]

[VS CODE: two extensions at top] Two lines at the very top. Create extension vector, and create extension pgcrypto. pgcrypto gives us random IDs. Vector comes from pgvector, and it lets PostgreSQL store meanings of text as numbers. We will use that in Module Six, to search runbooks by meaning. One database, many jobs. Fewer moving parts means fewer things to secure and fewer bills. [pause]

[ZOOM: api_keys key_hash] One more drawer to notice now, even though we use it at the very end of the course. API keys. Look at the column name: key hash. Not key. We never store the real key, only a fingerprint of it. If someone steals this table, they get fingerprints, not keys. [pause]

[FACE] Here is the principle behind all of this: design the data first. Code changes often. Data lives for years. If the drawers are right, the code that fills them can change freely. If the drawers are wrong, every change hurts. [pause]

[FACE] If SQL looks scary, here is the good news. You do not need to memorize any of it. You need to read it like a list of drawers and boxes. Create table means make a drawer. The words inside the brackets are the printed boxes on each card. That is ninety percent of what a schema file says. [pause]

[RECALL: Why do we store key_hash instead of the key?] Pause and answer: why store a key hash instead of the key itself? [pause] So stolen data gives a thief fingerprints, not working keys. Next, we put this database in our castle and look inside it. [ADVANCE]

## S2.2.2 · Build the ledger: PostgreSQL in your cluster

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`scripts/secrets-dev.sh`, `templates/postgres.yaml`), Terminal | NightWatch installed with `make up` | `\dt` lists 7 tables; `select id from tenants` returns `local` | pod Pending: Docker needs more disk · password auth failed: delete the postgres PVC and secret, run `make up` again |

### Script

[FACE] Now we put the ledger inside the castle, give it a password nobody ever types, and open its drawers with our own eyes. [ADVANCE]

[VS CODE: secrets-dev.sh] Open scripts, secrets dev dot sh. Read the first comment. Create dev secrets. Production uses External Secrets and your cloud's secret manager. Nothing here is written to disk or to Git. [pause]

[ZOOM: openssl rand -hex 24] This line makes the database password. openssl rand, dash hex, twenty-four. A random password that no human chooses and no human types. It goes straight into a Kubernetes secret called nightwatch postgres. It never touches a file in our repository. [pause]

[FACE] This is stays secure in one line. Most leaked passwords were typed by a person into a file that later got shared. If no person ever types it, it can't end up in a chat or a commit. [pause]

[VS CODE: templates/postgres.yaml] Now open the Helm template for postgres. It's a StatefulSet. A StatefulSet is like a Deployment that remembers who it is. Same name, same disk, every time it restarts. Exactly what a database needs. [pause]

[ZOOM: image pgvector] The image is pgvector, postgres sixteen. [ZOOM: POSTGRES_PASSWORD secretKeyRef] The password comes from our secret. [ZOOM: runAsNonRoot] The pod runs as a non-root user, with privilege escalation turned off. [ZOOM: volumeClaimTemplates] And it asks for five gigabytes of disk that survive restarts. [pause]

[VS CODE: networkpolicies.yaml] One more file. Network policies. Find the one called postgres agent only. It says: this database accepts connections from the agent, on port five four three two, and nobody else. That's an inner castle wall. Even if another pod gets compromised, it cannot reach our ledger. [pause]

[TERMINAL] Let's look inside. First, is the database running? [ZOOM: kubectl -n nightwatch get pods -l app.kubernetes.io/name=nightwatch-postgres] It should say Running. [pause]

[TERMINAL] Now open a database shell inside that pod. [ZOOM: kubectl -n nightwatch exec -it nightwatch-postgres-0 -- psql -U nightwatch] kubectl exec, nightwatch postgres zero, psql, user nightwatch. You're in. [pause]

[ZOOM: \dt] Type backslash d t. That lists the tables. Seven drawers: tenants, clusters, API keys, incidents, audit log, usage events, and runbook chunks. The agent built them itself, when it started, by running our migration. [pause]

[ZOOM: select id, name from tenants;] Now type select id comma name from tenants semicolon. One row: local, Local castle. That's you. [pause]

[YOU DO: open psql, list tables, select tenants] Your turn. Open the shell, list the tables, and find your tenant. Then type backslash q to leave. [pause]

[CHECKPOINT: 7 tables, tenant local] Your screen should show seven tables and one tenant. If the pod is stuck in Pending, Docker is out of disk space. Free some space and wait. If you see password authentication failed, an old secret and an old disk don't match. Delete both, run make up again, and they'll match. [pause]

[FACE] Why run the database inside the cluster at all, if production uses a managed one? Because on your laptop it costs nothing and you can see every part. In Module Eleven, one setting, postgres in cluster false, switches to the managed database in your cloud. Same schema, same code, different home. [pause]

[FACE] Wait a second. Did you notice that we just opened a shell inside a pod? Our own watchtower saw that. Check the Falcosidekick log and you'll find a shell-in-container alarm for nightwatch postgres zero. Our castle is already watching us. That's a good sign. [pause]

Recap: a random password nobody types, a database that runs as non-root, a wall that only lets the agent in, and seven drawers ready. Next, we make one of those drawers impossible to erase. [ADVANCE]

## S2.3.1 · Ink, not pencil: the append-only audit log

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board, VS Code (`001_init.sql` audit section, `store.py`) | board with two books; SQL file scrolled to audit_log | learner can explain why the audit log refuses UPDATE and DELETE | none |

### Script

[FACE] An audit log you can edit is not an audit log. It's a story someone can rewrite. Today we make our audit book permanent. Written in ink, not pencil. [ADVANCE]

[IPAD: concrete] Imagine a school test written in pencil. After it's graded, someone erases an answer and writes a better one. How would anyone know? Now imagine the same test in pen, and every correction must be a new line with a date and initials. You can still fix mistakes, but you can never hide them. [pause]

[IPAD: picture] Our audit log works like the pen. [BUILD: book with lines stacking down] New lines can only be added at the bottom. Old lines can never change, and can never be removed. If something was wrong, you add a new line that says so. That pattern has a name. [POP: append-only] Append-only. [pause]

[FACE] Why does a security tool need this? Because the first thing a smart attacker does after breaking in is clean up the evidence. If our audit log could be edited, an attacker with database access could delete the line that says, quarantine requested, or change who approved an action. An append-only log makes that kind of cover-up fail loudly. [pause]

[VS CODE: 001_init.sql audit_log] Let's read how we did it. Open the migration again and find create table audit log. Columns: an ID that counts up, the tenant, the incident ID, the actor, the event, a detail column in JSON, and the time. [pause]

[ZOOM: actor TEXT] The actor column is important. It tells us who did it. The agent. The responder. Or a human, written as human colon slack colon and their Slack ID. Every action has a name attached. [pause]

[ZOOM: CREATE OR REPLACE FUNCTION audit_log_is_append_only] Now the clever part. A small function that does one thing: raise an exception that says audit log is append-only. [ZOOM: CREATE TRIGGER audit_log_no_change] And a trigger that runs that function before any update or delete on the audit log, for every row. So the database itself refuses. Not our app. The database. [pause]

[FACE] Why put the rule in the database and not in our Python code? Because the Python code is not the only thing that can talk to the database. An admin with a shell could. A leaked password could. The deeper the rule lives, the more paths it protects. That's called defense in depth, and you'll hear it a lot in this course. [pause]

[VS CODE: store.py audit] Now open agent, nightwatch, store dot py. Find the audit method in PostgresStore. It only ever inserts. There is no update audit or delete audit method anywhere. Look at MemoryStore too, the version we use in tests. Same idea: it only appends to a list. [pause]

[ZOOM: json.dumps(detail, default=str)] And notice how the detail is saved: as JSON, with default equals str, so dates and other odd values never crash the write. An audit log that crashes is worse than no audit log, because it fails exactly when things are busy. [pause]

[FACE] Honest limit: a true database superuser can still drop the trigger. That's why in production we also export the audit log to a separate system, like your SIEM, where the same attacker has no access. One wall is good. Two walls are better. It's in our threat model doc. [pause]

[RECALL: Where does the append-only rule live: Python or the database?] Before we test it: where does the append-only rule live? [pause] In the database, as a trigger. Now let's try to break it, on purpose. [ADVANCE]

## S2.3.2 · Prove it: try to rewrite history

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal (psql) | at least one audit row exists (run `make attack-shell` first) | UPDATE and DELETE on audit_log both fail with "audit_log is append-only" | no rows: the agent needs an alarm first, run `make attack-shell` · ERROR relation does not exist: the agent has not started yet |

### Script

[FACE] Today we act like an attacker, and we try to erase our tracks. If our castle is built right, the castle wins. [ADVANCE]

[TERMINAL] First, let's make sure there's something in the audit book. Run make attack-shell, so the watchtower raises an alarm and the captain writes it down. [ZOOM: make attack-shell] Give it a few seconds. [pause]

[TERMINAL] Now open the database shell again. [ZOOM: kubectl -n nightwatch exec -it nightwatch-postgres-0 -- psql -U nightwatch] Same command as before. [pause]

[ZOOM: select id, actor, event, at from audit_log order by id;] Let's read the audit book. Select ID, actor, event, and at, from audit log, ordered by ID. You should see lines like alert received, from the actor agent, and triaged. Each one with a time. [pause]

[FACE] Now we put on the attacker's hat. Imagine we don't want anyone to know that alarm happened. [pause]

[TERMINAL] [ZOOM: delete from audit_log where event = 'alert_received';] Type: delete from audit log where event equals alert received. Press enter. [DEMO: ERROR: audit_log is append-only] And there it is. Error. Audit log is append-only. The database refused. [pause]

[TERMINAL] Let's try the sneakier way. Instead of deleting, let's change the actor, so it looks like someone else did it. [ZOOM: update audit_log set actor = 'nobody' where id = 1;] Update audit log, set actor equals nobody, where ID equals one. [DEMO: ERROR again] Same error. History cannot be rewritten. [pause]

[TERMINAL] But adding a new line? [ZOOM: insert into audit_log (tenant_id, actor, event) values ('local', 'human:me', 'note_added');] Insert into audit log, tenant local, actor human colon me, event note added. That works. Because adding is allowed. Correcting the record is always possible. Hiding it never is. [pause]

[YOU DO: try delete, try update, then insert a note] Your turn. Try the delete. Try the update. Watch both fail. Then add your own note line, and read it back. [pause]

[CHECKPOINT: two errors, one new row] Your screen should show two errors that say audit log is append-only, and one new row with your note. If you see no rows at all, the agent hasn't received an alarm yet. Run make attack-shell and wait a few seconds. If the table doesn't exist, the agent is still starting. Give it a minute and check the agent pod is Ready. [pause]

[FACE] I want you to remember this feeling. You had a shell inside the database, the most powerful seat in the room, and you still could not erase history. That's what good security design feels like. Not hoping people behave. Making the bad thing impossible, or at least loud. [pause]

[FACE] Let's connect it back to the three stays. Stays secure: the record can't be quietly changed. Stays up: if the agent restarts, the record is still there, because it lives in a database with its own disk. And stays affordable: we did all of this with a free database and twelve lines of SQL. No extra product to buy. [pause]

[FACE] Now think about the people who will rely on this record. An auditor asking how you handled an incident last quarter. A teammate taking over the night shift. A customer asking why their pod was quarantined. Every one of them needs to trust that what they read is what really happened. That trust is the product. [pause]

[TERMINAL] Type backslash q to leave the database shell. [pause]

Recap. We read the audit book, we tried to delete a line, we tried to change a line, and the database refused both. Then we added a note, because the truth can always grow. [WORLD: ledger building half lit] Our ledger is almost complete. One piece left: making sure no alarm gets lost before it reaches the ledger. That's the messenger road. [ADVANCE]

## S2.4.1 · The messenger road never drops a letter

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| iPad board, VS Code (`agent/nightwatch/bus.py`) | board with tower, road, captain; bus.py open | learner can explain ack, nak and term | none |

### Script

[FACE] An alarm that gets lost on the way to the ledger is worse than no alarm. You think you're protected, and you're not. Today we make sure the messenger road never drops a letter. [ADVANCE]

[IPAD: concrete] Think about a registered letter at the post office. The post office keeps the letter until someone signs for it. If nobody's home, they try again tomorrow. If the address is complete nonsense, they send it to a special office instead of trying forever. That's careful delivery. [pause]

[IPAD: picture] Our messenger road works exactly like that. It's called NATS, with a feature called JetStream. [BUILD: letters waiting on the road] Falco's messenger drops each alarm on the road. The road keeps it in a stream called NIGHTWATCH, for up to seven days. Our captain comes and picks up letters, ten at a time. And here's the key: the letter stays on the road until the captain signs for it. [pause]

[FACE] What if the captain restarts in the middle of reading? The letter was never signed for, so it's still on the road. When the captain comes back, it gets the letter again. No alarm lost. That's stays up, for data, not just for pods. [pause]

[VS CODE: bus.py run_consumer] Let's read the real code. Open agent, nightwatch, bus dot py. [ZOOM: add_stream] First, add stream, with our subjects and a max age of seven days. [ZOOM: pull_subscribe durable] Then pull subscribe, with durable equals nightwatch agent. Durable means the road remembers where our captain stopped reading, even across restarts. [ZOOM: ack_wait=120, max_deliver=5] Ack wait one hundred twenty seconds, and max deliver five. If we don't sign within two minutes, the road offers the letter again, up to five times. [pause]

[VS CODE: bus.py handle] Now the handle function. This is where we sign. Three outcomes. [pause]

[ZOOM: await msg.ack()] One: ack. We read the letter, turned it into an incident, and saved it in the ledger. Only then do we sign. Never before. If we signed first and then crashed while saving, the alarm would vanish. Order matters. [pause]

[ZOOM: await msg.term()] Two: term. The letter is garbage. Not valid JSON, or a source we don't know. Trying again won't help, so we tell the road: stop sending this one. Like the nonsense address. [pause]

[ZOOM: await msg.nak(delay=10)] Three: nak, with a ten-second delay. Something went wrong on our side. Maybe the database blinked. We say: not now, try again in ten seconds. And we log the full error, so a human can see it. [pause]

[FACE] Notice that broad catch for every other error. Normally I'd tell you not to catch everything. But here it's deliberate, and there's a comment saying why: retry later instead of losing the alert. When you break a rule, write down the reason. That's how a team trusts your code. [pause]

[IPAD: castle] So now the full path is safe. Tower shouts. Road holds the letter. Captain reads it, writes it in the ledger, writes the audit line, and only then signs. If anything breaks in the middle, the letter waits. [pause]

[FACE] Seven days of memory on the road is a choice, not a law. It is long enough to survive a long weekend outage, and short enough that the road does not fill your disk. You can change it in one line later. [pause]

[RECALL: When does the captain ack: before or after saving?] One question before our final demo. Does the captain sign, the ack, before or after saving to the ledger? [pause] After. Always after. Now let's see incidents come out the other end. [ADVANCE]

## S2.4.2 · Read the ledger through the API, and teach it back

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal, VS Code (`main.py` list_incidents) | port-forward to agent on 8080 running; playground namespace exists | `curl localhost:8080/api/incidents` returns at least one incident with status and alert.rule | empty list: wait 10 seconds after the attack · 401: an API key hash is configured, pass `-H "X-NightWatch-Key: ..."` |

### Script

[FACE] Our captain now remembers everything. Let's ask it, through its front door, what it remembers. Then we restart it on purpose, and prove nothing is lost. [ADVANCE]

[VS CODE: main.py list_incidents] Open main dot py and find get api incidents. It calls the store's list incidents, for your tenant, newest first. [ZOOM: Depends(tenant_from_key)] Notice the tenant comes from a function called tenant from key. On your laptop, with no keys set, you are the local tenant. In Module Twelve, each customer gets their own key, and this exact line keeps their data apart. [pause]

[TERMINAL] Make sure the tunnel to the agent is open. [ZOOM: kubectl -n nightwatch port-forward svc/nightwatch-agent 8080:8080] Then, in a second terminal, make a fresh alarm. [ZOOM: make attack-shell] [pause]

[TERMINAL] Now ask the captain. [ZOOM: curl -s localhost:8080/api/incidents | python3 -m json.tool | head -40] curl, localhost colon eighty eighty slash api slash incidents, piped into python's JSON tool so it's easy to read. [DEMO: incident JSON] There's our incident. An ID. Status: open. And inside, the alert, with the rule, NightWatch shell in container, the namespace playground, and the pod web. [pause]

[YOU DO: attack-shell, then curl incidents] Your turn. Make an alarm, then read it back through the API. [pause]

[CHECKPOINT: one incident with rule and status] Your screen should show at least one incident. If the list is empty, give it ten seconds and try again. The road, the captain, and the ledger each take a moment. If you get a four-oh-one, someone configured API keys. The lesson notes show how to pass yours in a header. [pause]

[TERMINAL] Now the real test. Let's restart the captain while alarms are flying. [ZOOM: make attack-shell & kubectl -n nightwatch rollout restart deploy/nightwatch-agent] Make an alarm, and at the same moment, restart the agent. [pause] Wait for the new pod to be Ready. Then ask again. [ZOOM: curl -s localhost:8080/api/incidents] [DEMO: the new incident is there] The alarm is there. The letter waited on the road while the captain was away, and the new captain picked it up. [pause]

[FACE] Let's light up the map. [WORLD: ledger lit · 2 of 12 blocks built] Two blocks built. A watchtower that sees. A ledger that remembers, with a tenant on every row, an audit book in ink, and a road that never drops a letter. [pause]

[FACE] Take a moment to appreciate what just happened. You restarted the brain of your security system in the middle of an attack, and it lost nothing. Many paid products cannot promise that. You built it in one module, on a laptop, for free. That is what boring, careful design buys you. [pause]

[CARD: Teach it back] Teach-back time. Sixty seconds, to someone you know. Explain why our audit log is like a test written in pen. Explain the registered letter, and when the captain signs for it. And show them one command: the delete that fails with append-only. If they say, oh, that's clever, you've got it. [pause]

[FACE] And if anything today felt like a lot, that is normal. You touched a database, a message road, an API and a restart test in one module. Go back to any section, run the commands again, and watch the same result appear. Repetition is how this becomes yours. [pause]

[FACE] Your tiny next step: run the curl one more time and find the created at time on your newest incident. Compare it to your clock. Under five minutes. [pause]

[RECALL: Name the three outcomes for a letter] For next lesson's warm-up: name the three things the captain can do with a letter. [pause] Ack, term, and nak. [pause]

[WORLD: next building glows] Next module, our captain opens its eyes. An alarm says a shell opened in a pod. But which pod? Who owns it? Is it dangerous? We teach the captain to look around, without ever touching anything. [pause]

[END CARD: Module 3 · The Captain's Eyes] See you there. [ADVANCE]

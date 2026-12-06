# Module 10 · The Night-Watch Log (v0.10.0)

**Part 2 · The Production Castle**
**Block added:** the night-watch log / it watches itself / Prometheus metrics, OpenTelemetry traces, the triage SLO, burn alerts, runbooks, chaos test
**Recording day:** Part 2, Block 2 · **Sections:** 8

---

## S10.1.1 · Who watches the night watch?

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with castle, nine blocks lit | learner can say what metrics, logs and traces each answer | none |

### Script

[FACE] Our castle watches your cluster all night. But here's an uncomfortable question. Who watches the night watch? If the captain gets slow, stuck, or crashes, how would you know? Today we give the castle a way to report on itself. [ADVANCE]

[IPAD: concrete] Think about a car. The dashboard shows a few numbers all the time: speed, fuel, engine temperature. One glance tells you if things are normal. Then there's the trip log some cars keep: every stop, every warning light, with a time. And if something goes really wrong, a mechanic can plug in and follow exactly what happened inside the engine, step by step. Three different tools, for three different questions. [pause]

[IPAD: picture] Software has the same three. [BUILD: gauge] Metrics are the dashboard gauges. Numbers over time. How many alarms per minute? How long does triage take? How many whispers were caught? [BUILD: notebook] Logs are the trip log. Lines of text with a time, describing events. Falling back to rules. Model failed. Alert will be redelivered. [BUILD: path with steps] And traces are the mechanic's step-by-step view. One request, followed through every part it touched, with how long each step took. [pause]

[FACE] Together they're called observability. It means: can you understand what's happening inside your system just by looking at what it reports? Without opening it up, without guessing. [pause]

[IPAD: castle] In our castle, observability is the night-watch log. [BUILD: a log book next to the captain] It's not the ledger. The ledger records what happened in your cluster: incidents and actions. The night-watch log records how the castle itself is doing: speed, health, and errors. One watches the castle's town. The other watches the castle. [pause]

[FACE] Why does this matter so much for a security tool? Because a broken security tool looks exactly like a quiet night. No alarms could mean nothing happened, or it could mean the captain stopped working at midnight. The only way to tell the difference is for the castle to report on itself, and to alert you when its own reports look wrong. [pause]

[FACE] So here's the plan for this module. We'll read the metrics the captain already exposes. We'll make a promise about speed, called an SLO, and write alerts that fire when we're breaking that promise. We'll turn on traces. We'll connect every alert to a runbook. And then we'll do something a little scary: we'll break the captain on purpose while alarms are flying, and prove that nothing is lost. [pause]

[FACE] A quiet castle should be quiet because it's safe, not because it's broken. [pause]

[FACE] This is stays up, at its fullest. Not just pods that restart, but a castle that knows when it's unhealthy, tells you, tells you what to do, and survives being broken. [pause]

[FACE] There's one more reason this matters, and it's about trust. When a customer asks, how do I know your security tool is actually working, you won't say, trust me. You'll show them the gauges, the promise, and the drill results. Evidence beats confidence, every time. [pause]

[FACE] Gauges, a log, and a mechanic: three ways to see inside. [pause]

[RECALL: Which tool answers "how long did each step of one request take?"] Quick check. Which tool answers: how long did each step of one request take? [pause] Traces, the mechanic's view. Let's read the gauges. [ADVANCE]

## S10.1.2 · The gauges: metrics the captain reports

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`agent/nightwatch/telemetry.py`, `pipeline.py` timer), Terminal | port-forward to agent on 8080; a few alarms already processed | `curl localhost:8080/metrics` shows `nightwatch_alerts_total`, `nightwatch_actions_total`, `nightwatch_triage_seconds_bucket` | empty counters: no alarms yet, run `make attack-shell` |

### Script

[FACE] Today we read the captain's dashboard gauges, in code and live, and learn to read the strange-looking format they come in. [ADVANCE]

[VS CODE: telemetry.py] Open agent, nightwatch, telemetry dot py. The first comment: the night-watch log, metrics for the SLO, traces for every request. [pause]

[ZOOM: ALERTS = Counter(...)] First gauge: alerts total, a counter, labeled by source. A counter only goes up. Falco, audit, trivy, kyverno, each counted separately. [ZOOM: ACTIONS = Counter(...)] Second: actions total, labeled by action and tier. How many quarantines, how many asks. [ZOOM: INJECTIONS] Third: injections total. Every whisper caught. [pause]

[ZOOM: TRIAGE_SECONDS = Histogram(... buckets=...)] And the most important one: triage seconds, a histogram. A histogram doesn't just store one number. It counts how many triages finished within half a second, within one second, two, five, ten, twenty, thirty, sixty, and a hundred twenty. Those are called buckets. [pause]

[FACE] Why buckets? Because averages lie. If nine triages take one second and one takes two minutes, the average is about thirteen seconds, which describes none of them. Buckets let us ask the honest question: what fraction finished within sixty seconds? That's the question our promise will be built on. [pause]

[ZOOM: def timer] The timer is a small helper. It notes the time when a block starts, and when it ends, it records the difference in the histogram. [VS CODE: pipeline.py] And in pipeline dot py, the whole process function runs inside that timer. From the moment an alert arrives to the moment the decision is saved. [pause]

[VS CODE: main.py /metrics] In main dot py, the metrics endpoint returns all of this in a format Prometheus understands. Prometheus is the most common open-source system for collecting metrics. [pause]

[TERMINAL] Let's read it live. Make a few alarms first. [ZOOM: make attack-shell && make attack-miner] Then ask for the metrics. [ZOOM: curl -s localhost:8080/metrics | grep nightwatch_] [pause]

[DEMO: metrics output] Let's read it together. Nightwatch alerts total, source falco, and a number. Nightwatch actions total, action quarantine pod, tier auto, one. Then nightwatch triage seconds bucket, with le equals point five, le equals one, and so on. Le means less than or equal. Each line says: this many triages took this long or less. And at the end, a count, and a sum. [pause]

[FACE] You can already do the SLO math by hand. Divide the sixty-second bucket by the count. If it's one, every triage was within sixty seconds. If it's point nine, ninety percent were. That fraction is the number our promise is about. [pause]

[YOU DO: make alarms and read the metrics] Your turn. Make a few alarms, read the metrics, and calculate your own sixty-second fraction by hand. [pause]

[CHECKPOINT: three metric families visible] You should see alerts total, actions total, and the triage buckets. If the counters are empty, no alarms have arrived since the captain started. Run make attack shell. [pause]

[FACE] And the logs? You've been reading them all course. The captain logs in JSON, one object per line, with a time, a level, and a message. JSON logs can be searched and filtered by any log system, in any cloud, without special parsing. Small choice, big difference at three in the morning. [pause]

[FACE] Keep these gauges small and meaningful. [pause]

[FACE] Recap. Counters for alerts, actions, and whispers. A histogram with buckets for triage time. A metrics endpoint in Prometheus format. And JSON logs. Next, we turn one of those numbers into a promise. [ADVANCE]

## S10.2.1 · A promise you can measure: the SLO

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with a pizza delivery promise | learner can state NightWatch's SLO and explain an error budget | none |

### Script

[FACE] Every good service makes promises. Today we write the castle's promise in a way a computer can check: an SLO. And you'll learn the idea that changed how many top teams think about reliability, the error budget. [ADVANCE]

[IPAD: concrete] Picture a pizza shop that promises: your pizza in thirty minutes, or it's free. Now be honest. Does every single pizza arrive in thirty minutes? No. Traffic, rain, a big order. So a smart shop actually aims for something like: ninety-five out of a hundred pizzas within thirty minutes. That's a promise they can keep, and measure. [pause]

[IPAD: picture] That's an SLO, a service level objective. [BUILD: three parts] It has three parts. What we measure: time from alert to decision. The target: within sixty seconds. And how often: ninety-five percent of the time, measured over an hour. [pause]

[CARD: SLO = 95% of alerts triaged within 60 seconds*] So our castle's promise is: ninety-five percent of alerts are triaged within sixty seconds. That's a practice number\*. You'll adjust it to your own castle after you measure it for a few weeks. [pause]

[FACE] Why sixty seconds? Because our auto-quarantine is only useful if it's fast. A miner that runs for an hour before we notice has already done its damage. And why ninety-five percent, not a hundred? Because a hundred percent is a promise nobody can keep. AI providers have slow moments. Networks blink. A promise you'll always break is not a promise, it's a wish. [pause]

[IPAD: picture] Now the clever idea. [BUILD: a jar of tokens] If we promise ninety-five percent, that means we're allowed five percent of slow triages. That five percent is a budget. We call it the error budget. [pause]

[FACE] The error budget changes how teams make decisions. If the budget is mostly unspent, the castle is healthy, and the team can try new things, like switching to a new AI model, or adding a new tower. If the budget is nearly spent, the team slows down, stops changing things, and fixes reliability first. The number decides, not the loudest person in the room. [pause]

[FACE] And how do we know when we're burning the budget too fast? We alert on it. If, over the last hour, fewer than ninety-five percent of alerts were triaged within sixty seconds, and that stays true for fifteen minutes, we page someone. Not on one slow triage. On a pattern. [pause]

[IPAD: castle] In castle words: the night-watch log doesn't wake you for one slow footstep. It wakes you when the watch has been slow for a while, which means something is really wrong. Maybe the AI provider is struggling. Maybe a noisy tower is flooding the road. Maybe the captain needs more room. [pause]

[FACE] Two more alerts complete the set. One: the captain is down, not reporting at all, for five minutes. That's the silent-night problem from the start of this module. Two: a spike of whispers, more than five in thirty minutes. Not a reliability problem, but a sign someone is probing your castle. [pause]

[RECALL: If our SLO is 95%, what is the error budget?] Check yourself. If our SLO is ninety-five percent, what's the error budget? [pause] Five percent of alerts are allowed to be slow. Next, the rules that check our promise. [ADVANCE]

## S10.2.2 · The rules that check the promise

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`templates/monitoring.yaml`, `values-eks.yaml`), Terminal | port-forward to agent on 8080 | learner computes the 60 s ratio from live metrics with the one-liner in the notes | ratio is "nan": no triages yet, make some alarms |

### Script

[FACE] Today we read the rules that check our promise, and since a full Prometheus stack is heavy for a laptop, we'll compute the same number by hand from the live metrics. [ADVANCE]

[VS CODE: monitoring.yaml] Open templates, monitoring dot yaml. Two parts, each turned on by a value. [ZOOM: ServiceMonitor] A ServiceMonitor tells the Prometheus Operator: please collect metrics from the captain's service, at slash metrics, every thirty seconds. [pause]

[ZOOM: PrometheusRule nightwatch-slo] Then a PrometheusRule. [ZOOM: record nightwatch:triage_within_60s:ratio_rate1h] First, a recording rule. It calculates, continuously, the rate of triages in the sixty-second bucket over the last hour, divided by the rate of all triages. That's our fraction. Saving it as a recorded number makes dashboards and alerts fast. [pause]

[ZOOM: alert NightWatchTriageSLOBurn expr < 0.95 for 15m] Then the burn alert. If the fraction is below point nine five, for fifteen minutes, fire. [ZOOM: labels severity page runbook slo-triage-latency] Labels: severity page, which tells your alerting tool to wake someone. And runbook: slo triage latency. Every alert names its runbook. [pause]

[ZOOM: NightWatchAgentDown absent(up ...) for 5m] The agent-down alert. Absent up for the captain, for five minutes. Absent is how Prometheus says: I haven't heard from it at all. [ZOOM: runbook agent-down] Runbook: agent down. [pause]

[ZOOM: NightWatchInjectionSpike increase(...[30m]) > 5] And the injection spike. More than five in thirty minutes. Severity ticket, not page. Important, but it doesn't need to wake someone. [pause]

[VS CODE: values-eks.yaml] Where are these turned on? Look at values for EKS, GKE, and AKS. Monitoring, service monitor true, prometheus rule true. In the cloud, you'll usually have the Prometheus Operator already, or a managed Prometheus service. On kind, they're off, because installing a whole monitoring stack would double the memory our laptops need. [pause]

[FACE] But we don't need the whole stack to understand the number. Let's compute it ourselves from the live metrics. [pause]

[TERMINAL] Make a handful of alarms. [ZOOM: for i in 1 2 3; do make attack-shell; done] Then run the one-liner from the lesson notes. It reads the metrics, finds the sixty-second bucket and the count, and divides. [ZOOM: curl -s localhost:8080/metrics | python3 -c "import sys,re; t=sys.stdin.read(); b=float(re.search(r'nightwatch_triage_seconds_bucket\{le=\"60.0\"\} (\S+)',t).group(1)); c=float(re.search(r'nightwatch_triage_seconds_count (\S+)',t).group(1)); print(f'{b/c:.3f} of triages within 60 s')"] [DEMO: 1.000 of triages within 60 s] One point zero zero zero. Every triage within sixty seconds. On your laptop, with rules or a fast model, that's normal. [pause]

[FACE] Why do we keep the monitoring rules in the same chart as the captain? Because the promise and the thing making the promise should ship together. When someone changes the captain, the alerts that judge it change in the same pull request, reviewed by the same people. Promises that live in a separate system tend to drift until nobody remembers what they mean. [pause]

[FACE] The real test comes later, in the cloud, with a real AI provider and real traffic. That's when this number tells you the truth about your castle. [pause]

[FACE] Numbers on a laptop are practice. Numbers in the cloud are the truth. [pause]

[YOU DO: compute your own ratio] Your turn. Make some alarms, run the one-liner, and write your ratio in the lesson worksheet. [pause]

[CHECKPOINT: a ratio between 0 and 1] You should get a number between zero and one. If it says nan, which means not a number, there were no triages yet. Make some alarms first. [pause]

[FACE] Same math, same promise, whether on a laptop or in the cloud. [pause]

[FACE] Recap. A ServiceMonitor to collect, a recording rule for the fraction, three alerts each with a severity and a runbook, turned on in the cloud and computed by hand on a laptop. Next, the mechanic's view: traces. [ADVANCE]

## S10.3.1 · Follow one alarm through the castle: traces

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board, VS Code (`telemetry.py` setup_tracing, `values.yaml` otelEndpoint) | board with a parcel-tracking sketch | learner can explain what a span is and how to turn tracing on | none |

### Script

[FACE] Metrics tell you that triage got slow. Traces tell you why. Today we turn on the mechanic's view, so you can follow a single alarm through every step of the castle and see where the time went. [ADVANCE]

[IPAD: concrete] When you order a parcel online, you can track it. Picked up at the warehouse, ten in the morning. Arrived at the sorting center, two in the afternoon. Out for delivery, next morning. Delivered. If it's late, you can see exactly which step took too long. [pause]

[IPAD: picture] A trace is parcel tracking for one request. [BUILD: a long bar with smaller bars inside] The whole request is the long bar. Inside it, smaller bars for each step: the database write, the Kubernetes read, the call to the gatekeeper, the call to Slack. Each small bar is called a span, with a start time and an end time. Look at the picture, and the slow step jumps out. [pause]

[FACE] Imagine your SLO alert fires. Triage is slow. Is it the AI provider? The database? The Kubernetes API? With metrics alone, you guess. With a trace, you look at one slow alarm and see: the call to the gatekeeper took forty seconds. Now you know where to look. [pause]

[IPAD] The standard for traces is called OpenTelemetry, or OTel. It's open, it's supported by almost every observability tool, and every cloud can receive it. You add OTel to your code once, and you can send traces to whichever tool your team likes. Jaeger and Grafana Tempo are free and open source. Each cloud has its own managed option too. [pause]

[VS CODE: telemetry.py setup_tracing] Let's read how the captain does it. Open telemetry dot py and find setup tracing. [ZOOM: if not endpoint: return] First line: if no endpoint is configured, do nothing. Tracing is off by default, so a laptop doesn't need a tracing server. [pause]

[ZOOM: TracerProvider Resource service.name] When an endpoint is set, it creates a tracer provider, with a resource that names our service: nightwatch agent. [ZOOM: BatchSpanProcessor OTLPSpanExporter] Spans are batched and sent over OTLP, the OpenTelemetry protocol, to your endpoint. Batching keeps it cheap. [ZOOM: FastAPIInstrumentor.instrument_app] And this one line instruments the whole FastAPI app automatically. Every request to the captain gets a trace, with no other changes to our code. [pause]

[VS CODE: values.yaml otelEndpoint] To turn it on, set agent, otel endpoint, in values dot yaml, to your collector's address. For example, an OpenTelemetry collector running in your monitoring namespace. [pause]

[FACE] Notice the pattern again. One open standard, one setting, and the choice of tool stays yours. The same idea as our model gatekeeper. Don't marry a vendor in your code. Plug into a standard, and keep your options open. [pause]

[FACE] What about cost? Traces can get expensive if you keep every single one forever. In production, teams usually sample, keeping, for example, all slow or failed traces and a small slice of normal ones. Your collector can do that without any change to the captain. [pause]

[FACE] And privacy. Traces record which steps ran and how long they took. Our captain doesn't put alert messages or secrets into span names. Keep it that way. Traces are often viewed by more people than incident records. [pause]

[RECALL: What is a span?] Check yourself. What's a span? [pause] One step inside a trace, with a start and an end. Next, what a human does when an alert fires. [ADVANCE]

## S10.3.2 · Every alert has a runbook

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`docs/runbooks/slo-triage-latency.md`, `agent-down.md`, `monitoring.yaml` labels) | runbooks open | learner can walk through slo-triage-latency step by step | none |

### Script

[FACE] An alert without a runbook is a smoke alarm with no exit map. It wakes you up, and then leaves you guessing. Today we connect every alert to a runbook, and walk through one as if it's three in the morning. [ADVANCE]

[FACE] Here's the rule we follow in this castle. Every alert that can page a human names a runbook. You saw it in the alert labels: runbook, slo triage latency. Runbook, agent down. Runbook, prompt injection. If you can't write a runbook for an alert, you probably shouldn't page anyone with it. [pause]

[VS CODE: slo-triage-latency.md] Open docs, runbooks, slo triage latency dot md. Notice the shape. When it fires. Check. Fix. Three headings, and a tired human can follow them without thinking hard. [pause]

[ZOOM: Check 1] Check one: gateway latency. Is the primary model slow? Look at the gateway's logs. If the primary is slow, the fallback should already be kicking in. [ZOOM: Check 2] Check two: the NATS backlog. Are alarms piling up on the road? The runbook gives the exact command to see pending messages. [ZOOM: Check 3] Check three: is the captain being throttled? Kubectl top pods shows CPU and memory. [pause]

[ZOOM: Fix] Then the fixes, matched to the checks. A slow model: lower the timeout, or switch the primary to a faster model. That's one line in values, thanks to our nicknames. A backlog from a noisy tower: tune the rule at the source, like we learned last module, and add a second captain replica. [pause]

[FACE] Look at how much of this you built already. Fallback models, a durable road, nicknames for models, tuning at the source. The runbook isn't new knowledge. It's the castle's design, written as steps. [pause]

[VS CODE: agent-down.md] Now agent down. Check: describe the captain's pod and read its logs. Common causes: the database isn't ready, a secret's key name is wrong, or an image can't be pulled. [ZOOM: Why this is not an emergency for alerts] And my favorite section: why this is not an emergency for alerts. Alarms wait on NATS for up to seven days and are processed when the captain returns. [pause]

[FACE] That section matters for humans. A runbook that says, stay calm, nothing is being lost, here's why, prevents panic fixes at three in the morning. Panic fixes cause more outages than the original problem. A good runbook lowers your heart rate. [pause]

[FACE] And remember the royal library from Module Six. These runbooks are in the same folder the captain reads. So the castle's own alerts and the castle's own advice live side by side, for humans and for the AI. [pause]

[YOU DO: write a runbook for the injection spike alert] Your turn. The injection spike alert names the prompt injection runbook. Open it, and add a short section called when the spike alert fires, with two checks of your own. Keep it to plain steps. [pause]

[CHECKPOINT: a new section with two steps] You should have a new section with a heading and two numbered steps. [pause]

[FACE] One last habit. After every real page, ask: did the runbook help? If a step was missing, wrong, or confusing, fix the runbook before you go back to sleep. Or, at least, first thing in the morning. Runbooks that get used get better. [pause]

[FACE] Recap. Every paging alert names a runbook. Runbooks follow when, check, fix. They're built from the castle's own design, they calm people down, and they get better after every real night. Now, the scary part. Let's break the captain. [ADVANCE]

## S10.4.1 · Chaos, on purpose: the fire drill

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with a steady-state line and a "break here" marker | learner can state a steady-state hypothesis for NightWatch | none |

### Script

[FACE] We've said many times that the castle loses no alarm if the captain restarts. Saying it is easy. Today we plan how to prove it, by breaking the captain on purpose while alarms are flying. This is called chaos engineering. [ADVANCE]

[IPAD: concrete] Schools run fire drills. Not because they expect a fire, but because they want to know, before a real fire, that everyone knows the way out, the doors open, and the alarm is loud enough. A drill on a calm Tuesday is much cheaper than finding out during a real fire. [pause]

[IPAD: picture] Chaos engineering is a fire drill for software. [BUILD: flat line labeled steady state] It has four steps. First, describe normal. That's called the steady state. For our castle: every alarm sent becomes exactly one incident. [BUILD: hypothesis] Second, make a guess, a hypothesis: if the captain disappears for a minute while alarms are sent, every alarm still becomes an incident when it comes back. [BUILD: lightning bolt] Third, break something on purpose. [BUILD: check] Fourth, check whether the steady state held. [pause]

[FACE] If it held, you've proven something real. If it didn't, you found a weakness on a calm day, in a playground, instead of during a real attack. Either way, you win. [pause]

[FACE] Write the hypothesis down before you start. [pause]

[FACE] Here's our drill. We'll stop the captain completely, by scaling it to zero. While it's gone, we'll put exactly twenty fake alarms on the messenger road, directly, using a small NATS tool. Then we'll bring the captain back. Our hypothesis: exactly twenty new incidents appear, no more, no fewer. [pause]

[FACE] Why put alarms directly on the road, instead of running attacks? Because we want an exact count. Real Falco alarms vary: a shell might trigger one alarm or two. For a drill, we want a number we can check precisely. Twenty in, twenty out. [pause]

[FACE] Why does our design survive this? Let's predict it before we test it. The alarms land on NATS JetStream. The stream keeps them for seven days. The captain's consumer is durable, so the road remembers where the captain stopped. When the captain returns, it picks up the twenty unread letters. Each one becomes an incident in PostgreSQL, which kept all the old incidents, because it has its own disk. Then the captain signs for each letter. [pause]

[FACE] And what could go wrong? If we'd acknowledged letters before saving, some would vanish. If the stream weren't durable, the captain might start from the newest message and skip the twenty. If incidents lived only in memory, old incidents would vanish on restart. Every one of those mistakes is common in real systems. Our drill checks them all at once. [pause]

[FACE] A good drill is boring when it passes. [pause]

[FACE] A safety note for chaos in real companies. Start in a playground. Then staging. Only run chaos in production after your team agrees, during working hours, with a way to stop instantly. Chaos without a plan is just an outage. [pause]

[FACE] Plan the drill, then run the drill, then trust the result. [pause]

[RECALL: What's the steady state for our drill?] Check yourself. What's the steady state for our drill? [pause] Every alarm sent becomes exactly one incident. Let's run it. [ADVANCE]

## S10.4.2 · Lab: twenty alarms, no captain, nothing lost, and teach it back

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal | in-cluster PostgreSQL running; `make demo` run; port-forward to agent ready to restart | incident count increases by exactly 20 after the captain returns | count off by more: other alarms arrived, run the drill right after `make demo` · nats-box cannot connect: use the service name `nightwatch-nats` |

### Script

[FACE] Fire drill time. Twenty alarms. No captain. Let's see if the castle keeps its promise. [ADVANCE]

[TERMINAL] Step one: count the incidents we have now. [ZOOM: curl -s localhost:8080/api/incidents | python3 -c "import json,sys; print(len(json.load(sys.stdin)))"] Write the number down. [pause]

[TERMINAL] Step two: make the captain disappear. [ZOOM: kubectl -n nightwatch scale deploy/nightwatch-agent --replicas=0] [ZOOM: kubectl -n nightwatch get pods -l app.kubernetes.io/name=nightwatch-agent] No captain pods. Your port forward will drop too. That's expected. [pause]

[TERMINAL] Step three: put twenty alarms on the road. We start a small pod with the NATS command-line tool, inside the nightwatch namespace, so it can reach the road. [ZOOM: kubectl -n nightwatch run nats-box --image=natsio/nats-box:0.14.5 --restart=Never --command -- sleep 600] Then publish twenty copies of our miner drill alarm. [ZOOM: kubectl -n nightwatch exec nats-box -- sh -c 'for i in $(seq 1 20); do nats --server nats://nightwatch-nats:4222 pub alerts.falco "{\"rule\":\"NightWatch crypto miner process\",\"priority\":\"Critical\",\"output\":\"drill $i\",\"output_fields\":{\"k8s.ns.name\":\"playground\",\"k8s.pod.name\":\"drill-$i\"}}"; done'] Twenty messages, each with its own number. [pause]

[TERMINAL] Let's peek at the road. [ZOOM: kubectl -n nightwatch exec nats-box -- nats --server nats://nightwatch-nats:4222 consumer info NIGHTWATCH nightwatch-agent] Look for unprocessed messages: twenty. The letters are waiting. [pause]

[TERMINAL] Step four: bring the captain back. [ZOOM: kubectl -n nightwatch scale deploy/nightwatch-agent --replicas=1 && kubectl -n nightwatch rollout status deploy/nightwatch-agent] Wait for ready. Reopen the port forward. Give it a few seconds to read the road. [pause]

[TERMINAL] Step five: count again. [ZOOM: curl -s localhost:8080/api/incidents | python3 -c "import json,sys; print(len(json.load(sys.stdin)))"] [DEMO: previous count + 20] Exactly twenty more. [POP: 20 in, 20 out] The steady state held. Nothing lost. [pause]

[TERMINAL] Clean up the drill pod. [ZOOM: kubectl -n nightwatch delete pod nats-box] And run make demo to clear the drill's quarantine orders. [pause]

[YOU DO: run the fire drill] Your turn. Count, stop the captain, publish twenty, check the road, bring it back, and count again. [pause]

[FACE] Twenty letters waited on the road. Not one was dropped. [pause]

[CHECKPOINT: exactly 20 more incidents] You should see exactly twenty more. If you see more, other alarms arrived during the drill. Run it again right after make demo. If the NATS tool can't connect, check the server address uses the service name nightwatch nats. [pause]

[FACE] Think about what you just did. You took away the brain of your security system completely, while twenty alarms arrived, and the castle didn't lose one. Most teams only hope their system can do that. You proved it, with a number, in a few minutes, and you can run the same drill again after every big change. That's how principal engineers sleep at night. [pause]

And here's the next level, for later. Run this drill in CI, on every pull request that touches the bus, the store, or the pipeline. Then a change that breaks durability can never merge. A drill you run once is a test. A drill you run on every change is a guarantee. [pause]

[FACE] Write down the before and after counts in your notes. [pause]

[FACE] Let's light up the map. [WORLD: the night-watch log lit · 10 of 12 blocks built] Ten blocks built. The castle now reports its own speed and health, makes a promise it can measure, alerts when it's breaking that promise, can be traced step by step, hands every alert a runbook, and survives losing its captain without losing a single alarm. [pause]

[CARD: Teach it back] Teach-back. Sixty seconds. Explain the car dashboard, trip log, and mechanic: metrics, logs, and traces. Explain the pizza promise and the error budget. And tell the fire drill: twenty in, captain gone, twenty out. [pause]

[FACE] Your tiny next step: put your own sixty-second ratio in your notes, with today's date. That's the first point on your castle's reliability chart. [pause]

[RECALL: Name the three alerts and their runbooks] For next time: name the three alerts. [pause] SLO burn, agent down, and injection spike. [pause]

[WORLD: next building glows] Next module, the castle leaves your laptop. We build real clusters on Amazon, Google, and Microsoft clouds with Terraform, run it on OpenShift, let GitOps keep them all in sync, and tear everything down so the bill stays tiny. [pause]

[END CARD: Module 11 · Every Kingdom] See you there. [ADVANCE]

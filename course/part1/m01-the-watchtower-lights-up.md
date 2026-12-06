# Module 1 · The Watchtower Lights Up (v0.1.0)

**Part 1 · The Night Watch on Your Laptop**
**Block added:** the watchtower / the agent hears alarms / agent pod + Falco + NATS on kind
**Recording day:** Part 1, Block 1 · **Sections:** 8 · **Prompter pace:** 100 WPM

---

## S1.1.1 · Cold open: the castle that never sleeps

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, then Browser (dashboard) and Terminal | `make up` done, `make watchtowers` done, `make demo` run, dashboard port-forwarded on 3000, terminal font 20 pt | none yet, just watch | none |

### Script

[FACE] At two in the morning, a container in your cluster starts mining cryptocurrency. Nobody is awake. By the time you see the bill, the damage is done. Today, that ends. [pause]

I am Emmanuel, and in this course you will build NightWatch: an AI security engineer that lives inside your Kubernetes cluster and never sleeps. [pause]

Let me show you the finished castle first. Then we will tear it down and build it from zero together, one block at a time. [ADVANCE]

[TERMINAL] [ZOOM: make attack-miner] Watch this. I type one command: make attack-miner. This starts a fake miner. It is completely safe. It is just a small program with a miner's name, so our alarms have something to catch. [pause]

[BROWSER: dashboard] Now look at the map room, our dashboard. A new incident appears. Severity: critical. And look at the sentence it wrote for us: a container looks like it is mining cryptocurrency. Plain words. No hunting through logs. [POP: contained] And the status says contained. [pause]

What does contained mean? NightWatch put that pod in quarantine. It cut the pod off from the network, so it cannot talk to anything, in or out. It did that in seconds\*, without waking anybody up. [pause]

[FACE] Now here is the part I care about most. NightWatch did not delete anything. It did not change your permissions. It did not run some random command an AI dreamed up. It picked one safe action from a short list we wrote ourselves, and a separate guard checked that action before doing it. [pause]

If it wanted to do something bigger, like delete a pod, it would ring a bell. That bell is a message in Slack, and it waits for a human to say yes. And if nobody answers? The answer is no. [pause]

That is the whole idea of this course, in one sentence. [POP: The AI proposes. Only the guard acts.] The AI proposes. Only the guard acts. [pause]

[WORLD: full castle map lit] Here is the map of everything you will build. We call it the castle. The watchtowers hear the alarms. The messenger road carries them. The captain reads them and explains them. The scribe writes everything down. The bell asks a human. And the guards' hands close the gate. [pause]

Every one of those has a real name too. Falco. NATS. A Python agent. PostgreSQL. Slack. A Kubernetes operator. You will meet each one, and you will build each one. [pause]

By the end, this castle runs on your laptop, and on Amazon, Google, and Microsoft clouds, and on OpenShift. The same castle, everywhere. [pause]

[FACE] Three promises before we start. [CARD: 3 payoffs checklist] One: you will build a real security platform that stays up, stays affordable, and stays secure from day one. Two: you will understand every part well enough to explain it to someone else. Three: you will know exactly how to let AI help you without letting it hurt you. [pause]

[FACE] Who is this course for? If you have never touched Kubernetes, you are in the right place. Every command is shown exactly, every new word is explained the first time it appears, and every lesson ends with a checkpoint so you know you are on track. If you are already an engineer, stay with me too. The safety design you will build here is the part most AI projects skip, and it is exactly what a security team or a buyer will ask you about. [pause]

Now the map goes dark. [WORLD: map fades to empty grounds] Your map starts empty. Just the ground. Let's light up the first tower. [ADVANCE]

## S1.1.2 · The map, the stays, and your tools

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| iPad board, then Terminal | blank board; terminal with `docker --version`, `kind version`, `kubectl version --client`, `helm version` ready | all four tools print a version | Docker not running: start Docker Desktop · `kind: command not found`: install kind, reopen the terminal |

### Script

[FACE] Before we build, let's draw the plan, and let's check our tools. Both take a few minutes, and both save you hours later. [ADVANCE]

[IPAD] I'm going to draw our castle the way a kid would. [BUILD: ground line] First the ground. That is your cluster, the land everything sits on. [BUILD: tower] A tall tower on the left. That is the watchtower. Its job is to notice things. [BUILD: road] A road from the tower to the middle. That is the messenger road. [BUILD: captain] In the middle, the captain. The captain reads every message and decides what it means. [pause]

[BUILD: bell and guards] On the right, a bell and a pair of hands. The bell asks a human. The hands do the work. And notice: I draw the hands far away from the captain. That distance is on purpose. The one who thinks is not the one who acts. [pause]

[FACE] Now, three words you will hear in every lesson. [POP: Stays up · Stays affordable · Stays secure] Stays up. Stays affordable. Stays secure. [pause]

Stays up means it keeps running, and if a part falls over, nothing is lost. Stays affordable means it costs as little as possible, and you can switch it all off with one command. Stays secure means it is safe from the very first version. Not later. First. [pause]

A lot of tutorials say, make it work now, secure it later. Later never comes. So in this course, version one already has a health check, already has a cost label, and already has no passwords hiding in the code. [pause]

[TERMINAL] Now our tools. You need four. [ZOOM: docker --version] Docker runs containers on your laptop. Think of it as a tiny shipping container yard. [ZOOM: kind version] kind builds a whole Kubernetes cluster inside Docker. The name means Kubernetes in Docker. [ZOOM: kubectl version --client] kubectl is how you talk to Kubernetes. [ZOOM: helm version] And Helm installs apps into Kubernetes, like an app store with recipes. [pause]

Type each of these four commands. Each one should print a version number. If one fails, pause the video, follow the link in the lesson notes, install it, and come back. I'll wait right here. [pause]

[YOU DO: run the four version commands] [pause]

Most people get stuck in one of two places. If Docker says it cannot connect, Docker Desktop is not running. Open it and wait for the whale icon to settle. If your terminal says kind is not found, you installed it but your terminal is old. Close it and open a fresh one. That's it. Totally normal. [pause]

[TERMINAL] Last step: get the code. [ZOOM: git clone] Clone the NightWatch repository from the link in your lesson, and move into the folder. Then type make help. [ZOOM: make help] Look at that list. Every job in this project is one command. Make up. Make test. Make down. You never have to remember long commands. [pause]

[FACE] One more promise about cost. Everything in Part One runs on your laptop for free. You do not need a cloud account, a credit card, or an AI subscription to finish it. When we get to the clouds in Part Two, I will show you the exact command that removes everything when you are done, so nothing keeps billing you while you sleep. [pause]

[FACE] Recap: we drew the castle, we learned the three stays, and our four tools are ready. [RECALL: Who acts in our castle: the captain or the guards?] Quick question before we move on. In our castle, who acts: the captain, or the guards? Say it out loud. [pause] The guards. The captain only proposes. Next, we build the ground itself. [ADVANCE]

## S1.2.1 · The castle grounds: what a cluster really is

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| iPad board, then Face | board with the castle from S1.1.2, cluster drawn as ground | learner can say "a cluster is computers working as one" | none |

### Script

[FACE] Everything we build needs somewhere to live. That somewhere is a Kubernetes cluster. Let's make that word simple before we type a single command. [ADVANCE]

[IPAD: restaurant] Picture a busy restaurant. There are several cooks in the kitchen. There is a manager with a clipboard who decides which cook makes which dish. If a cook goes home sick, the manager gives that cook's orders to someone else. The customers never notice. [pause]

[IPAD: picture] Now let's turn that into a picture. [BUILD: boxes] The cooks are computers. In Kubernetes we call them nodes. The manager is called the control plane. And each dish is a pod, which is one running app, wrapped in a box called a container. [pause]

So a cluster is just this: a group of computers that act like one big computer, with a manager that keeps every app running. That's all. [POP: cluster = computers working as one] [pause]

[FACE] Why does a security agent care about this? Because every attack in Kubernetes happens to one of these things. Someone gets into a pod. Someone changes who is allowed to do what. Someone runs something they should not run on a node. If you know the parts, you know where to look. [pause]

[IPAD: castle] Now back to our castle. The cluster is the ground the castle stands on. Pods are the buildings in the town. Namespaces are neighborhoods. A namespace is just a named area that keeps apps apart, like the shop neighborhood and the playground neighborhood. [pause]

Remember the playground. In this course we will run every fake attack in a namespace called playground. That keeps our experiments far away from anything important. Good habit: practice attacks in a playground, never in the town square. [pause]

[FACE] Two more words and then we build. [POP: kubectl] kubectl is how you speak to the manager. You say, kubectl, get me the pods, and the manager answers with a list. [POP: kind] And kind is how we get a cluster for free on our own laptop. It runs each node as a Docker container. So our whole castle ground fits on your computer. [pause]

Why start on a laptop and not in the cloud? Two reasons. It costs nothing, so you can break it as many times as you want. And it is exactly the same Kubernetes you will use on Amazon, Google, Microsoft, and OpenShift later. Same commands. Same castle. [pause]

[IPAD: real] Here is the real thing we are about to make. [BUILD: two boxes labeled control-plane and worker] Two nodes. One control plane, the manager. One worker, the cook. That is small, cheap, and enough to run everything in Part One. [pause]

[FACE] And one more thing about the ground. A cluster on its own trusts everyone inside it. By default, any pod can talk to any other pod. That's like a castle with no inner walls. Later we will build walls called network policies, and our guards will use them to lock a bad pod in place. Keep that in your head. It comes back in Module Eight. [pause]

[FACE] Let me say the whole picture once more, slowly, because it is the ground for everything else. Computers are nodes. The manager is the control plane. Apps run in pods. Pods live in neighborhoods called namespaces. And we talk to the manager with kubectl. Five words. If those five feel familiar, you are ready for the rest of the course. [pause]

[RECALL: What is a pod, in restaurant words?] Before you click on: in restaurant words, what is a pod? [pause] A dish. One running app. Great. Now let's build the ground for real. [ADVANCE]

## S1.2.2 · Build the ground: your kind cluster

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal + VS Code | no kind cluster named nightwatch (`kind get clusters` empty); VS Code open on `scripts/` | `kubectl get nodes` shows 2 nodes Ready | port already allocated: delete old kind clusters · nodes NotReady: wait 60 seconds and check again |

### Script

[FACE] Now we lay the ground. One script, about two minutes, and you will have a real Kubernetes cluster running on your laptop. [ADVANCE]

[VS CODE: scripts/kind-config.yaml] Open the file scripts slash kind config dot yaml. It is tiny. It says: make a cluster with two nodes. A control plane and a worker. That's the restaurant manager and one cook. [pause]

There is a comment at the top I want you to notice. It says kind version zero point twenty-four and newer enforces network policy out of the box. That matters. Remember the castle walls? Our quarantine depends on network policies actually working. On older kind versions they would be ignored, and our gate would not close. So we check this on day one. [pause]

[VS CODE: scripts/kind-up.sh] Now open kind up dot sh. Read it with me, line by line. It loads some helper functions. It checks that kind and kubectl exist. If a cluster called nightwatch already exists, it says so and moves on. If not, it creates one with our config file. Then it creates a namespace called nightwatch, and labels it with a pod security level. [pause]

That label is our first security habit. It tells Kubernetes: in this neighborhood, block pods that ask for dangerous powers. Day one. Not later. [pause]

[TERMINAL] Let's run it. [ZOOM: ./scripts/kind-up.sh] Type dot slash scripts slash kind dash up dot sh. You will see kind pulling an image, preparing nodes, and starting the control plane. This can take a minute or two the first time. Grab some water. [pause]

[DEMO: kind create cluster output] And done. You should see a green check that says castle grounds ready. [pause]

[YOU DO: run kind-up.sh] Your turn. Pause the video and run it. [pause]

[TERMINAL] Now let's ask the manager what we have. [ZOOM: kubectl get nodes] Type kubectl get nodes. Two lines. nightwatch control plane, and nightwatch worker. Both should say Ready. [pause]

[CHECKPOINT: two nodes Ready] Your screen should look like mine now. Two nodes. Both Ready. If yours says NotReady, wait a minute and run it again. Nodes need a moment to start their network. [pause]

Two common snags. If kind says a port is already allocated, you have an old cluster still running. Type kind get clusters, then kind delete cluster with that name, and try again. And if Docker runs out of memory, open Docker Desktop settings and give it at least four gigabytes. Both are normal. Both are fixed in a minute. [pause]

[TERMINAL] One more command, just to see our neighborhood. [ZOOM: kubectl get namespaces] kubectl get namespaces. There it is. nightwatch. Our castle's home neighborhood. [pause]

[FACE] And here's the affordable part. When you finish for the day, one command removes everything: make down. No cluster left running, no surprise costs, even later in the cloud. Try to make that a habit from today. [pause]

[TERMINAL] Let's also peek at what kind actually made. [ZOOM: docker ps] Type docker ps. You will see two containers, one for each node. Your whole cluster is just two containers on your laptop. That is why it is free, and that is why you can throw it away and rebuild it in two minutes whenever you want. [pause]

Recap: we read the config, we ran one script, and we have two healthy nodes and a nightwatch namespace. [WORLD: ground lights up] The ground on our map is now solid. Next, we raise the first watchtower. [ADVANCE]

## S1.3.1 · The watchtower: how Falco sees footsteps

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| iPad board, then Browser (falco.org rules page) | board with ground drawn; browser on the Falco default rules page | learner can say what a system call is in one sentence | none |

### Script

[FACE] A castle without a watchtower is a castle that finds out too late. Our watchtower is a tool called Falco. Let's understand how it sees, before we install it. [ADVANCE]

[IPAD: concrete] Imagine a building with a smart floor. Every footstep makes a little sound. You do not need to see the person. You hear where they walk, how fast, and which doors they open. If someone walks into the vault at three in the morning, the floor knows. [pause]

[IPAD: picture] Computers have footsteps too. They are called system calls. [BUILD: app box, arrow to kernel box] Every time a program wants to do something real, like open a file, start another program, or connect to the internet, it has to ask the operating system's core, the kernel. That ask is a system call. Footsteps on the floor. [pause]

[BUILD: Falco listening at the kernel] Falco sits right there, at the kernel, and listens to those footsteps for every container on the node. It uses a technology called eBPF, which lets small, safe programs watch inside the kernel without changing it. [pause]

[FACE] Then Falco compares the footsteps to a list of rules. A rule is like a sentence. If a shell starts inside a container, tell me. If a program connects to a known mining port, tell me. If someone reads the password file, tell me. When a rule matches, Falco raises an alarm. [pause]

[BROWSER: Falco rules] Here is what a real rule looks like. It has a name, a condition, an output message, and a priority. The priority tells us how serious it is. Notice, Warning, Error, Critical. We will turn those priorities into our own severity levels in a moment. [pause]

[IPAD: castle] In our castle, Falco is the watchtower. It does not fight. It does not decide. It just watches and shouts. That separation keeps things simple. The watchtower is good at one thing: seeing. [pause]

[FACE] Now an honest note. Falco needs special power on each node to listen to the kernel. It runs with privileges our own NightWatch pods will never have. That's normal for this kind of tool, and it's why we keep Falco separate from NightWatch. If you ever run this on OpenShift, there's one extra permission step, and the runbook in the docs folder shows it. [pause]

[IPAD] Where does the shout go? Falco comes with a helper called Falcosidekick. Think of it as the tower's messenger. It takes every alarm and sends it somewhere. In our castle, it sends it down the messenger road. [BUILD: road from tower] That road is a tool called NATS. We'll meet it properly in a few minutes. [pause]

[FACE] We also add two rules of our own, just for this course. One catches a process named like a crypto miner. One catches a shell started inside a running container. They live in our Helm values file, and you will see them in the next section. They only watch. They never change anything. [pause]

[FACE] Why not just read the application logs instead? Because attackers do not write polite log lines. A program can lie in its logs. It cannot hide its footsteps from the kernel. That is why runtime security tools listen at this level. Logs tell you what an app says it did. System calls tell you what it actually did. [pause]

[RECALL: What is a system call, in castle words?] Pause and answer this: in castle words, what is a system call? [pause] A footstep on the smart floor. Falco is the one listening. Now let's raise the tower and hear our first footstep. [ADVANCE]

## S1.3.2 · Raise the tower: install Falco and hear the first alarm

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`values.yaml`), Terminal | kind cluster up; `helm repo` list clean; `make demo` not yet needed | `kubectl -n nightwatch get pods` shows falco pods Running; an alarm appears in the Falcosidekick log | Falco CrashLoop on old kernels: set `falco.driver.kind=ebpf` · no alarm: the exec ran too fast, run attack-shell again |

### Script

[FACE] Time to raise the watchtower and hear our very first alarm. This is our first demo moment, so watch closely. [ADVANCE]

[VS CODE: deploy/helm/nightwatch/values.yaml] Open deploy, helm, nightwatch, values dot yaml, and scroll to the section called falco. This is where we tell Helm how to set up the watchtower. [pause]

[ZOOM: driver kind modern_ebpf] driver kind, modern eBPF. That's the listening method we just talked about. [ZOOM: customRules] Below that, custom rules. Here are our two course rules. NightWatch crypto miner process: it fires when a process named xmrig, minerd, or similar starts in a container. And NightWatch shell in container: it fires when a shell starts by exec, not as the container's normal start. [pause]

[ZOOM: falcosidekick nats] Then Falcosidekick. Enabled, with a NATS address and a subject template that says alerts dot falco. Every Falco alarm will travel down the road with that label. [pause]

[VS CODE: Chart.yaml] Quick look at Chart dot yaml. Our chart depends on two other charts, NATS and Falco, from their official homes. Helm will fetch them for us. [pause]

[TERMINAL] Let's install. [ZOOM: make up] We use make up. It builds the ground if needed, builds our images, creates development secrets, and installs the chart. The first run takes several minutes because it downloads images. [pause]

[DEMO: make up output] While it runs, notice the green checks. Images built and loaded. Dev secrets in place. And the note that says no model key means rule-based triage only. That's fine. We don't need AI yet. [pause]

[YOU DO: make up] Your turn. Run make up, and let it finish. [pause]

[TERMINAL] Now let's see the tower. [ZOOM: kubectl -n nightwatch get pods] kubectl, dash n nightwatch, get pods. You'll see falco pods, one per node, a falcosidekick pod, and NATS. All Running. [pause]

[CHECKPOINT: falco pods Running] Your screen should look like this now. If a Falco pod keeps restarting, your kernel may be older. The stuck card in the lesson shows a one-line fix. [pause]

[TERMINAL] Now the demo moment. In one terminal, follow the messenger's log. [ZOOM: kubectl logs -f deploy/nightwatch-falcosidekick] kubectl logs, follow, falcosidekick. In a second terminal, run make attack-shell. [ZOOM: make attack-shell] This starts a small web server in the playground and opens a shell inside it. Totally safe. [pause]

[DEMO: alarm appears] And there it is. [POP: first alarm] Our first alarm. Shell in container, with the pod name, the namespace, and the command. The watchtower heard a footstep, and the messenger carried it to the road. [pause]

[TERMINAL] Let's read the alarm together, field by field. [ZOOM: rule] The rule name says what happened. [ZOOM: priority] The priority says how loud to shout. [ZOOM: k8s.pod.name] The pod name and namespace say where. [ZOOM: proc.cmdline] And the command line says exactly what ran. Those four fields are the raw material our captain will turn into a plain-words explanation in Module Four. [pause]

[FACE] Take a second with that. Something happened inside a container, and within seconds\*, our system knew about it. Most teams don't have that. [pause]

[FACE] Notice what did not happen. Nothing was blocked. Nothing was deleted. The watchtower only saw and shouted. That is exactly right for now. Seeing comes first. If you cannot see an attack, no amount of automation will save you. In the next modules we teach the castle to remember, to understand, and only much later, to act. [pause]

If you don't see the alarm, the shell ran very fast and you might have missed the line. Run make attack-shell again while watching. That's it. [pause]

Recap: we read the rules, installed the tower with one command, and heard our first alarm travel down the road. [WORLD: watchtower lights up · 1 of 12 blocks built] One block lit. Next, we wake up the captain. [ADVANCE]

## S1.4.1 · The captain wakes: health checks from day one

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`agent/nightwatch/main.py`, `config.py`), iPad | VS Code with both files open; board with castle | learner can explain liveness vs readiness | none |

### Script

[FACE] The watchtower can shout, but nobody is listening yet. Time to wake the captain. And the very first thing we teach the captain is how to say, I'm alive. [ADVANCE]

[IPAD: concrete] Think about a night guard on duty. Every hour, the supervisor radios: are you awake? The guard answers: yes. If the guard stops answering, the supervisor sends someone. That check is so simple, and it saves so much trouble. [pause]

[IPAD: picture] Kubernetes does exactly this with two questions. [BUILD: two arrows to captain] Question one: are you alive? That's called liveness. If the answer is no, Kubernetes restarts the container. Question two: are you ready to work? That's readiness. If the answer is no, Kubernetes stops sending work, but does not restart you. [pause]

Why two questions? Because a guard can be awake but still putting on boots. Alive, not ready. We don't want to restart a guard who is just getting dressed. [pause]

[VS CODE: main.py healthz] Now the real code. Open agent, nightwatch, main dot py. Find the function called healthz. It returns status ok and the version. That's the are-you-alive answer. [ZOOM: readyz] Right below it, readyz. It returns two hundred when the app has finished starting, and five-oh-three while it's starting or shutting down. That's the are-you-ready answer. [pause]

[VS CODE: templates/agent.yaml probes] And in the Helm chart, in templates, agent dot yaml, you'll see readiness probe pointing at slash readyz, and liveness probe pointing at slash healthz. Kubernetes will ask these questions every ten and twenty seconds. [pause]

[FACE] This is stays up, on day one. Not a big monitoring system. Just a captain that can answer, I'm alive, and I'm ready. [pause]

[VS CODE: config.py] Now open config dot py. This is where every setting lives. Tenant ID. Cluster name. The NATS address. The database address. And look carefully: there is no password written anywhere in this file. Every value comes from an environment variable that starts with NIGHTWATCH underscore. Secrets come from Kubernetes secrets, which come from a vault in production. [pause]

[ZOOM: dry_run: bool = True] And look at this line. dry run equals true. By default, every action NightWatch takes is pretend. It shows what it would do, without doing it. That's stays secure on day one. You will turn it off deliberately, later, when you trust it. [pause]

[VS CODE: agent.yaml labels] One more habit. In the Helm helpers file, every resource gets a label called cost center, nightwatch. That label is how you'll find every cent this project costs, later in the cloud. Stays affordable, on day one. [pause]

[FACE] So before our captain can read a single alarm, it already has a health check, it has no secrets in code, it defaults to dry run, and it carries a cost label. That's what building like a principal engineer looks like. Small habits, from the first line. [pause]

[FACE] Here is the principal engineer habit hiding in this lesson. Before you write the clever part of any system, write the boring part that tells you whether it is running. Health checks, labels, safe defaults. They take five minutes on day one, and they take five weeks to add after something goes wrong in production. [pause]

[RECALL: Alive but not ready: does Kubernetes restart it?] Quick check. If the captain is alive but not ready, does Kubernetes restart it? [pause] No. It just waits and sends no work. Now let's see the captain answer for real. [ADVANCE]

## S1.4.2 · Ask the captain: is the night watch on duty?

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal, Browser | `make up` complete; no port-forward running | `curl localhost:8080/healthz` returns `{"status":"ok","version":"1.0.0"}`; `make check-up` all green | connection refused: the port-forward stopped, start it again · agent not Ready: check that the postgres pod is Running |

### Script

[FACE] Let's ask our captain the two questions ourselves, then run our first stays-up check, and finish Module One with a teach-back. [ADVANCE]

[TERMINAL] First, is the captain running? [ZOOM: kubectl -n nightwatch get pods] kubectl, dash n nightwatch, get pods. Find nightwatch agent. It should say one of one, Running. Next to it, the responder, postgres, NATS, and the watchtower pods. [pause]

[TERMINAL] Now let's talk to the captain directly. Kubernetes keeps the captain inside the cluster, so we open a private tunnel called a port forward. [ZOOM: kubectl -n nightwatch port-forward svc/nightwatch-agent 8080:8080] kubectl port forward, service nightwatch agent, port eighty eighty. Leave that running. [pause]

[TERMINAL: second tab] In a second terminal, ask: are you alive? [ZOOM: curl localhost:8080/healthz] curl localhost colon eighty eighty slash healthz. [POP: status ok] Status ok, version one point zero point zero. The captain is awake. [pause]

[YOU DO: port-forward and curl healthz] Your turn. Open the tunnel, ask the question, and see the answer. [pause]

[CHECKPOINT: status ok] Your screen should show status ok. If you see connection refused, your tunnel stopped. Go back to the first terminal and start the port forward again. If the agent is not ready, check that the postgres pod is Running. The captain waits for its ledger before it says ready. That's readiness doing its job. [pause]

[TERMINAL] Now our first check command. [ZOOM: make check-up] make check dash up. This script checks that the agent and the responder rolled out, and that health answers. [DEMO: green checks] Three green checks. Agent running. Responder running. Healthz answers. That's stays up, proven by a command, not a feeling. [pause]

[FACE] Let's step back and look at what you've built in Module One. [WORLD: map with ground and watchtower lit] You have castle grounds: a two-node cluster. You have a watchtower: Falco listening to footsteps. You have a messenger road: NATS, carrying alarms. And you have a captain who is awake, healthy, and has no secrets in its code. [pause]

You also have three habits that most teams never build. A health check. A cost label. Dry run by default. [pause]

[TERMINAL] Let's also ask the captain the second question. [ZOOM: curl -i localhost:8080/readyz] curl dash i, localhost colon eighty eighty slash readyz. Look for two hundred OK at the top. Ready for work. Now you have seen both answers with your own eyes, alive and ready, and you know exactly what Kubernetes is asking every few seconds. [pause]

[CARD: Teach it back] Now the most important part. The teach-back. Find someone. A friend, a sibling, a coworker. In sixty seconds, explain this. [pause] What a watchtower does in our castle. What a system call is, using the smart floor. And show them one command: make attack-shell, and the alarm it creates. [pause] If you can teach it, you own it. [pause]

[FACE] And if you got stuck anywhere today, that is part of building, not a sign you are behind. Every engineer I know has typed a command, seen an error, and fixed it. The stuck cards in the lesson notes cover the two most common snags for every step. Read them, fix it, and keep going. The castle waits for you. [pause]

[FACE] Your tiny next step, under five minutes: run make attack-shell one more time, and read the full alarm line out loud. Every word. [pause]

[RECALL: Name the four tools from Module One] And for our next lesson's warm-up, try to name all four tools from today. [pause] kind, kubectl, Helm, and Falco. [pause]

[WORLD: next building glows] Next module, our captain gets a memory. Because an alarm you forget is an alarm you never had. We build the scribe's ledger. [pause]

[END CARD: Module 2 · The Scribe's Ledger] See you there. [ADVANCE]

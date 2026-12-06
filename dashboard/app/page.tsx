// The map room: what the night watch saw, what it did, and what it is waiting on.
// Rendered on the server; the API key never reaches the browser.

export const dynamic = "force-dynamic";

type Incident = {
  id: string;
  status: string;
  created_at: string;
  injection_flagged: boolean;
  alert: { rule: string; namespace: string | null; pod: string | null; severity: string; source: string };
  triage: { summary: string; severity: string; proposed_action: string; decided_by: string } | null;
};

const API = process.env.NIGHTWATCH_API_URL ?? "http://nightwatch-agent:8080";
const KEY = process.env.NIGHTWATCH_API_KEY;

async function load<T>(path: string, fallback: T): Promise<T> {
  try {
    const res = await fetch(`${API}${path}`, {
      headers: KEY ? { "X-NightWatch-Key": KEY } : {},
      cache: "no-store",
    });
    if (!res.ok) return fallback;
    return (await res.json()) as T;
  } catch {
    return fallback;
  }
}

const SHAPE: Record<string, string> = {
  critical: "▲", high: "▲", medium: "◆", low: "●", info: "●",
};

export default async function Page() {
  const [incidents, usage] = await Promise.all([
    load<Incident[]>("/api/incidents", []),
    load<Record<string, number>>("/api/usage", {}),
  ]);
  const contained = incidents.filter((i) => i.status === "contained").length;
  const waiting = incidents.filter((i) => i.status === "waiting_approval").length;

  return (
    <main>
      <h1>NightWatch · Map room</h1>
      <p className="sub">
        {incidents.length} incidents · {contained} contained ✓ · {waiting} waiting for a yes →
      </p>

      <section className="stays" aria-label="The three stays">
        <div className="card">
          <h3>✓ Stays up</h3>
          <p>Alerts wait safely on the messenger road if the agent restarts.</p>
        </div>
        <div className="card">
          <h3>✓ Stays affordable</h3>
          <p>
            {(usage.tokens ?? 0).toLocaleString()} AI tokens and {usage.triage ?? 0} triages in the
            last 30 days.
          </p>
        </div>
        <div className="card">
          <h3>✓ Stays secure</h3>
          <p>The AI only reads and proposes. Only the responder can act.</p>
        </div>
      </section>

      {incidents.length === 0 ? (
        <p className="empty">No incidents yet. The castle is quiet. Run make demo to see one.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Severity</th>
              <th>What happened</th>
              <th>Where</th>
              <th>Action</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {incidents.map((i) => {
              const sev = i.triage?.severity ?? i.alert.severity;
              return (
                <tr key={i.id}>
                  <td className={`sev ${sev}`}>{SHAPE[sev] ?? "●"} {sev}</td>
                  <td>
                    {i.triage?.summary ?? i.alert.rule}
                    {i.injection_flagged ? " (injected text caught)" : ""}
                  </td>
                  <td>{i.alert.namespace}/{i.alert.pod ?? "-"}</td>
                  <td>{i.triage?.proposed_action ?? "-"} <small>({i.triage?.decided_by ?? "-"})</small></td>
                  <td className={`status ${i.status}`}>{i.status.replace("_", " ")}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}
    </main>
  );
}

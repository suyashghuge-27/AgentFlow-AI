
import { useState } from "react";
import {
  Bot, FolderOpen, Terminal, CheckCircle2, XCircle,
  Play, Sparkles, Clock, FileText, ArrowRight,
  Loader2, ShieldCheck
} from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:8000";

function App() {
  const [command, setCommand] = useState("");
  const [plan, setPlan] = useState(null);
  const [planId, setPlanId] = useState("");
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [executing, setExecuting] = useState(false);
  const [status, setStatus] = useState("idle");

  const addLog = (message, type = "info") => {
    setLogs((old) => [
      { message, type, time: new Date().toLocaleTimeString() },
      ...old
    ]);
  };

  async function generatePlan() {
    if (!command.trim()) return;

    setLoading(true);
    setPlan(null);
    setPlanId("");
    setStatus("planning");
    addLog("Sending command to AI planner...");

    try {
      const response = await fetch(`${API}/api/plan`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ command })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Planning failed");
      }

      setPlan(data.plan);
      setPlanId(data.plan_id);
      setStatus("awaiting_approval");
      addLog("AI plan generated successfully", "success");

    } catch (error) {
      setStatus("error");
      addLog(error.message, "error");

    } finally {
      setLoading(false);
    }
  }

  async function executePlan(approved) {
    if (!planId) return;

    setExecuting(true);

    try {
      const response = await fetch(`${API}/api/execute`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          plan_id: planId,
          approved
        })
      });

      const text = await response.text();

      let data;

      try {
        data = JSON.parse(text);
      } catch {
        throw new Error(
          `Backend returned an invalid response: ${text || "Empty response"}`
        );
      }

      if (!response.ok) {
        throw new Error(data.detail || "Execution failed");
      }

      if (data.status === "rejected") {
        setStatus("rejected");
        addLog("Plan rejected by user", "error");

      } else if (data.status === "completed") {
        setStatus("completed");

        addLog("All operations completed successfully", "success");

        // Display execution results and verification status
        data.results.forEach((item) => {
          addLog(
            `${item.action} | Status: ${item.status} | Verified: ${
              item.verified ? "YES" : "NO"
            } | Result: ${JSON.stringify(item.result)}`,
            item.verified ? "success" : "error"
          );
        });

      } else {
        setStatus("error");
        addLog(data.error || "Execution failed", "error");
      }

      setPlanId("");

    } catch (error) {
      setStatus("error");
      addLog(error.message, "error");

    } finally {
      setExecuting(false);
    }
  }

  const statusLabel = {
    idle: "Ready",
    planning: "Planning",
    awaiting_approval: "Awaiting approval",
    completed: "Completed",
    rejected: "Rejected",
    error: "Error"
  };

  return (
    <div className="app">
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon"><Bot size={25} /></div>
          <div>
            <h2>AgentFlow</h2>
            <span>Desktop Automation</span>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <div className="nav-item active">
          <FolderOpen size={18} /> Dashboard
        </div>

        <div className="nav-item">
          <Terminal size={18} /> Execution Logs
        </div>

        <div className="sidebar-bottom">
          <ShieldCheck size={19} />
          <div>
            <strong>Safe execution</strong>
            <span>Approval required</span>
          </div>
        </div>

      </aside>

      <main className="main">

        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace / Dashboard</span>
            <h1>AI Automation Dashboard</h1>
          </div>

          <div className="connection">
            <span className="online-dot"></span> Backend connected
          </div>
        </header>

        <section className="welcome">
          <div>
            <div className="eyebrow">
              <Sparkles size={14} /> INTELLIGENT AUTOMATION
            </div>

            <h2>What should I do for you today?</h2>

            <p>
              Describe a task in natural language.
              Your AI agent will plan it before execution.
            </p>
          </div>

          <div className="welcome-icon">
            <Bot size={65} />
          </div>
        </section>

        <section className="command-card">

          <label>YOUR COMMAND</label>

          <textarea
            value={command}
            onChange={(e) => setCommand(e.target.value)}
            placeholder="Example: Organize my files into folders based on their file extensions..."
          />

          <div className="command-footer">

            <span>
              <ShieldCheck size={15} />
              Only demo_workspace is accessible
            </span>

            <button
              onClick={generatePlan}
              disabled={loading || !command.trim()}
            >
              {loading
                ? <Loader2 className="spin" size={17} />
                : <Sparkles size={17} />
              }

              {loading ? "Generating..." : "Generate Plan"}
            </button>

          </div>
        </section>

        <div className="section-heading">

          <div>
            <h3>Execution Plan</h3>
            <p>Review AI-generated steps before approving.</p>
          </div>

          <span className={`status status-${status}`}>
            {statusLabel[status]}
          </span>

        </div>

        <section className="plan-card">

          {plan ? (
            <>

              <div className="plan-title">

                <div className="plan-icon">
                  <FileText size={21} />
                </div>

                <div>
                  <h3>{plan.goal}</h3>
                  <span>{plan.steps.length} planned operations</span>
                </div>

              </div>

              <div className="steps">

                {plan.steps.map((step, index) => (
                  <div className="step" key={index}>

                    <div className="step-number">
                      {index + 1}
                    </div>

                    <div className="step-content">

                      <strong>
                        {step.action.replaceAll("_", " ")}
                      </strong>

                      <p>{step.description}</p>

                      {step.source && (
                        <code>From: {step.source}</code>
                      )}

                      {step.destination && (
                        <code>To: {step.destination}</code>
                      )}

                    </div>

                    <ArrowRight size={17} className="step-arrow" />

                  </div>
                ))}

              </div>

              {status === "awaiting_approval" && (

                <div className="approval">

                  <span>
                    <ShieldCheck size={17} />
                    Review all steps before approving.
                  </span>

                  <div>

                    <button
                      className="reject-btn"
                      disabled={executing}
                      onClick={() => executePlan(false)}
                    >
                      <XCircle size={16} /> Reject
                    </button>

                    <button
                      className="approve-btn"
                      disabled={executing}
                      onClick={() => executePlan(true)}
                    >
                      {executing
                        ? <Loader2 className="spin" size={16} />
                        : <Play size={16} />
                      }

                      {executing ? "Executing..." : "Approve & Execute"}
                    </button>

                  </div>

                </div>
              )}

            </>
          ) : (

            <div className="empty">
              <FolderOpen size={38} />
              <strong>No execution plan yet</strong>
              <p>Enter a command above to generate your first AI plan.</p>
            </div>

          )}

        </section>

        <div className="section-heading logs-heading">

          <div>
            <h3>Activity Logs</h3>
            <p>Live activity from your automation agent.</p>
          </div>

          <span className="log-count">
            {logs.length} events
          </span>

        </div>

        <section className="logs-card">

          {logs.length ? (

            logs.map((log, index) => (

              <div className="log-row" key={index}>

                {log.type === "success"
                  ? <CheckCircle2 className="success-icon" size={17} />
                  : log.type === "error"
                    ? <XCircle className="error-icon" size={17} />
                    : <Clock size={17} />
                }

                <span>{log.message}</span>

                <time>{log.time}</time>

              </div>

            ))

          ) : (

            <div className="empty-log">
              No activity yet. Your agent logs will appear here.
            </div>

          )}

        </section>

        <footer>
          AgentFlow · AI Desktop Automation Agent · Hackathon Prototype
        </footer>

      </main>
    </div>
  );
}

export default App;

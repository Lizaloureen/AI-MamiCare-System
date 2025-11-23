import { useEffect, useMemo, useState } from "react";
import { fetchMetrics } from "../api";
import LanguageSelector from "./LanguageSelector";
import { UI_COPY } from "../constants/uiCopy";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api").replace(/\/$/, "");

function MoodDashboard({ sessionId, language, userId }) {
  const [moodData, setMoodData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [days, setDays] = useState(7);
  const [sessionScope, setSessionScope] = useState("all"); // "current", "last3", "all"

  useEffect(() => {
    if (!userId) return;

    async function loadMoodHistory() {
      try {
        setLoading(true);
        setError("");
        const response = await fetch(`${API_BASE_URL}/chat/mood-history?user_id=${userId}&days=${days}&session_scope=${sessionScope}`);
        
        if (!response.ok) {
          if (response.status === 404) {
            setError("No mood data yet. Continue chatting to build your mood history.");
          } else if (response.status === 500) {
            // Server error - try to get error message from response
            try {
              const errorData = await response.json();
              setError(errorData.detail || "Server error while loading mood data.");
            } catch {
              setError("Server error while loading mood data. Please try again later.");
            }
          } else {
            throw new Error(`Failed to load mood history (${response.status})`);
          }
          setMoodData(null);
          return;
        }
        
        const data = await response.json();
        
        // Handle empty data response
        if (data && (data.data_points === 0 || data.total_interactions === 0)) {
          setMoodData(data); // Set it so the message displays
        } else {
          setMoodData(data);
        }
      } catch (err) {
        console.error("Mood history error:", err);
        // More specific error message
        if (err.name === 'TypeError' && err.message.includes('fetch')) {
          setError("Cannot connect to server. Please check if the backend is running.");
        } else {
          setError("Unable to load mood data. Please try again later.");
        }
      } finally {
        setLoading(false);
      }
    }

    loadMoodHistory();
  }, [userId, days, sessionScope]);

  if (!userId) {
    return (
      <div className="card" style={{ marginBottom: "1.5rem" }}>
        <h2>📊 Mood Trends</h2>
        <p style={{ fontSize: "0.9rem", color: "#6b7280", marginTop: "0.5rem" }}>
          Start a conversation to track your mood patterns over time.
        </p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="card" style={{ marginBottom: "1.5rem" }}>
        <h2>📊 Mood Trends (Last {days} Days)</h2>
        <p style={{ fontSize: "0.9rem", color: "#6b7280" }}>Loading mood data...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card" style={{ marginBottom: "1.5rem" }}>
        <h2>📊 Mood Trends</h2>
        <p style={{ fontSize: "0.9rem", color: "#ef4444" }}>{error}</p>
      </div>
    );
  }

  // Check if data is empty or has no interactions
  if (!moodData || moodData.data_points === 0 || moodData.total_interactions === 0) {
    return (
      <div className="card" style={{ marginBottom: "1.5rem" }}>
        <h2>📊 Mood Trends</h2>
        <p style={{ fontSize: "0.9rem", color: "#6b7280", marginTop: "0.5rem" }}>
          {moodData?.message || "Continue chatting to build your mood history and see insights here."}
        </p>
      </div>
    );
  }

  const alerts = moodData.alerts || [];
  const trends = moodData.trends || {};
  const moodDataPoints = moodData.mood_data?.daily_averages || [];

  return (
    <div className="card" style={{ marginBottom: "1.5rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "start", marginBottom: "1rem", gap: "1rem", flexWrap: "wrap" }}>
        <div>
          <h2>📊 Mood Trends</h2>
          <p style={{ fontSize: "0.85rem", color: "#6b7280", marginTop: "0.25rem" }}>
            {moodData.total_interactions || 0} conversations analyzed
          </p>
        </div>
        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
          <select
            value={sessionScope}
            onChange={(e) => setSessionScope(e.target.value)}
            style={{
              padding: "0.5rem",
              borderRadius: "0.5rem",
              border: "1px solid #d1d5db",
              fontSize: "0.875rem"
            }}
          >
            <option value="current">This conversation</option>
            <option value="last3">Last 3 conversations</option>
            <option value="all">All conversations</option>
          </select>
          <select
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
            style={{
              padding: "0.5rem",
              borderRadius: "0.5rem",
              border: "1px solid #d1d5db",
              fontSize: "0.875rem"
            }}
          >
            <option value="1">Last 1 day</option>
            <option value="7">Last 7 days</option>
            <option value="14">Last 14 days</option>
            <option value="30">Last 30 days</option>
          </select>
        </div>
      </div>

      {/* Alerts */}
      {alerts.length > 0 && (
        <div style={{ marginBottom: "1rem" }}>
          {alerts.map((alert, idx) => (
            <div
              key={idx}
              style={{
                padding: "0.75rem",
                borderRadius: "0.5rem",
                marginBottom: "0.5rem",
                backgroundColor: alert.severity === "high" ? "#fee2e2" : "#fef3c7",
                borderLeft: `4px solid ${alert.severity === "high" ? "#dc2626" : "#f59e0b"}`
              }}
            >
              <p style={{ margin: 0, fontSize: "0.875rem", fontWeight: "600", color: alert.severity === "high" ? "#991b1b" : "#92400e" }}>
                {alert.severity === "high" ? "⚠️ High Priority" : "ℹ️ Notice"}
              </p>
              <p style={{ margin: "0.25rem 0 0 0", fontSize: "0.875rem", color: alert.severity === "high" ? "#7f1d1d" : "#78350f" }}>
                {alert.message}
              </p>
            </div>
          ))}
        </div>
      )}

      {/* Trends Summary */}
      {moodDataPoints.length > 0 && (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: "1rem", marginBottom: "1rem" }}>
          <div style={{ padding: "0.75rem", backgroundColor: "#f9fafb", borderRadius: "0.5rem" }}>
            <p style={{ margin: 0, fontSize: "0.75rem", color: "#6b7280", textTransform: "uppercase" }}>Sentiment Trend</p>
            <p style={{ margin: "0.25rem 0 0 0", fontSize: "1.125rem", fontWeight: "600", color: "#111827" }}>
              {trends.sentiment_trend === "improving" ? "📈 Improving" : trends.sentiment_trend === "worsening" ? "📉 Worsening" : "➡️ Stable"}
            </p>
          </div>
          <div style={{ padding: "0.75rem", backgroundColor: "#f9fafb", borderRadius: "0.5rem" }}>
            <p style={{ margin: 0, fontSize: "0.75rem", color: "#6b7280", textTransform: "uppercase" }}>Risk Trend</p>
            <p style={{ margin: "0.25rem 0 0 0", fontSize: "1.125rem", fontWeight: "600", color: "#111827" }}>
              {trends.risk_trend === "improving" ? "📈 Improving" : trends.risk_trend === "worsening" ? "📉 Worsening" : "➡️ Stable"}
            </p>
          </div>
          {trends.consecutive_negative_days > 0 && (
            <div style={{ padding: "0.75rem", backgroundColor: "#fef2f2", borderRadius: "0.5rem" }}>
              <p style={{ margin: 0, fontSize: "0.75rem", color: "#991b1b", textTransform: "uppercase" }}>Negative Days</p>
              <p style={{ margin: "0.25rem 0 0 0", fontSize: "1.125rem", fontWeight: "600", color: "#7f1d1d" }}>
                {trends.consecutive_negative_days} consecutive
              </p>
            </div>
          )}
        </div>
      )}

      {/* Daily Mood Chart (Simple) */}
      {moodDataPoints.length > 0 && (
        <div>
          <p style={{ fontSize: "0.875rem", fontWeight: "600", marginBottom: "0.5rem" }}>Daily Sentiment</p>
          <div style={{ display: "flex", gap: "0.25rem", alignItems: "end", height: "60px" }}>
            {moodDataPoints.map((day, idx) => {
              const height = Math.abs(day.sentiment_score) * 50 + 10; // Scale to 10-60px
              const isPositive = day.sentiment_score >= 0;
              return (
                <div
                  key={idx}
                  style={{
                    flex: 1,
                    height: `${height}px`,
                    backgroundColor: isPositive ? "#10b981" : "#ef4444",
                    borderRadius: "2px",
                    opacity: 0.7,
                    transition: "opacity 0.2s"
                  }}
                  title={`${day.date}: ${day.sentiment_score.toFixed(2)}`}
                />
              );
            })}
          </div>
          <div style={{ display: "flex", justifyContent: "space-between", marginTop: "0.5rem" }}>
            <span style={{ fontSize: "0.75rem", color: "#6b7280" }}>
              {moodDataPoints[0]?.date}
            </span>
            <span style={{ fontSize: "0.75rem", color: "#6b7280" }}>
              {moodDataPoints[moodDataPoints.length - 1]?.date}
            </span>
          </div>
        </div>
      )}

      {moodDataPoints.length === 0 && (
        <p style={{ fontSize: "0.875rem", color: "#6b7280", textAlign: "center", padding: "1rem 0" }}>
          No mood data yet. Continue chatting to build your mood history.
        </p>
      )}
    </div>
  );
}

function MetricsPanel({ copy, metrics, loading, error, lastUpdated }) {
  return (
    <div className="metrics-panel card">
      <h2>{copy.metricsTitle}</h2>
      <p className="metrics-subtitle">{copy.metricsSubtitle}</p>
      {lastUpdated && (
        <p className="metrics-updated">
          {copy.metricsUpdatedLabel}: {new Date(lastUpdated).toLocaleString()}
        </p>
      )}
      {loading && <p className="metrics-status">{copy.metricsLoading}</p>}
      {error && error !== "" && <p className="metrics-error">{copy.metricsError}</p>}
      {!loading && metrics.length === 0 && (
        <div className="metrics-empty-state">
          <p className="metrics-status">{copy.metricsEmpty}</p>
          <p style={{ fontSize: "0.85rem", color: "#6b7280", marginTop: "0.5rem" }}>
            {error
              ? "Unable to load metrics. The system is using heuristic-based models as fallback."
              : "Metrics will appear here once models are trained. The system is currently using heuristic-based models."}
          </p>
        </div>
      )}
      {!loading && !error && metrics.length > 0 && (
        <ul className="metrics-list">
          {metrics.map((item) => (
            <li key={item.name} className="metrics-item">
              <div className="metrics-item-header">
                <h3>{item.name}</h3>
                <span className="metrics-pill">{item.metrics.f1.toFixed(2)} F1</span>
              </div>
              <div className="metrics-grid">
                <div className="metrics-stat">
                  <span className="metrics-stat-value">{(item.metrics.precision * 100).toFixed(0)}%</span>
                  <span className="metrics-stat-label">Precision</span>
                </div>
                <div className="metrics-stat">
                  <span className="metrics-stat-value">{(item.metrics.recall * 100).toFixed(0)}%</span>
                  <span className="metrics-stat-label">Recall</span>
                </div>
                <div className="metrics-stat">
                  <span className="metrics-stat-value">{(item.metrics.f1 * 100).toFixed(0)}%</span>
                  <span className="metrics-stat-label">F1 Score</span>
                </div>
              </div>
              <p className="metrics-description">{item.description}</p>
              <p className="metrics-notes">{item.notes}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

const RESOURCE_SECTIONS = [
  {
    icon: "🧭",
    title: "How to use MamiCare",
    body: [
      "Set your chat language then share how you’re feeling or what you need.",
      "Use the quick prompts for inspiration or type freely—long or short.",
      "If a crisis banner appears, reach out to local services listed in the reply.",
    ],
  },
  {
    icon: "📝",
    title: "Understanding EPDS",
    body: [
      "The Edinburgh Postnatal Depression Scale screens mood across 10 questions.",
      "Scores aren’t a diagnosis but highlight when to connect with a clinician.",
      "We never store identifying information alongside EPDS responses.",
    ],
  },
  {
    icon: "📞",
    title: "Crisis resources",
    body: [
      "Kenya Ministry of Health Mental Health Hotline: 1199",
      "Befrienders Kenya: +254 722 178 177",
      "If you or baby are in danger, visit the nearest clinic or call emergency services.",
    ],
  },
];

export default function SupportToolkit({ language, onLanguageChange, userId }) {
  const [metrics, setMetrics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState("");
  const [sessionId, setSessionId] = useState(null);
  const copy = useMemo(() => UI_COPY[language] || UI_COPY.en, [language]);

  // Fetch latest session for mood tracking
  useEffect(() => {
    async function fetchLatestSession() {
      if (!userId) {
        setSessionId(null);
        return;
      }
      try {
        const response = await fetch(`${API_BASE_URL}/chat/sessions?user_id=${userId}`);
        if (response.ok) {
          const sessions = await response.json();
          if (sessions && sessions.length > 0) {
            setSessionId(sessions[0].session_id || sessions[0].id);
          } else {
            setSessionId(null);
          }
        } else {
          console.warn("Failed to fetch sessions:", response.status);
          setSessionId(null);
        }
      } catch (err) {
        console.warn("Could not fetch latest session:", err);
        setSessionId(null);
      }
    }
    fetchLatestSession();
  }, [userId]);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        setError("");
        const data = await fetchMetrics();
        if (data && data.models) {
          setMetrics(data.models);
          setLastUpdated(data.last_updated || "");
        } else {
          // If response structure is unexpected, show empty state
          setMetrics([]);
          setError("");
        }
      } catch (err) {
        console.error("Failed to load metrics:", err);
        // Clear error to show empty state instead of error message
        // The system still works with heuristic metrics
        setMetrics([]);
        setError("");
        // Log for debugging but don't show error to user
        console.warn("Metrics endpoint unavailable, showing empty state. System uses heuristic models.");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  return (
    <section className="support-page">
      <div className="card support-hero">
        <div>
          <h2>{copy.supportHeroTitle}</h2>
          <p>{copy.supportHeroLead}</p>
        </div>
        <LanguageSelector
          value={language}
          onChange={onLanguageChange}
          label={copy.languageLabel}
        />
      </div>

      <div className="toolkit-grid">
        {RESOURCE_SECTIONS.map((section) => (
          <article className="card toolkit-card" key={section.title}>
            <span className="toolkit-icon" aria-hidden="true">
              {section.icon}
            </span>
            <h3>{section.title}</h3>
            <ul>
              {section.body.map((point) => (
                <li key={point}>{point}</li>
              ))}
            </ul>
          </article>
        ))}
      </div>

      {/* Mood Dashboard - NEW FEATURE */}
      <MoodDashboard sessionId={sessionId} language={language} userId={userId} />

      <MetricsPanel
        copy={copy}
        metrics={metrics}
        loading={loading}
        error={error}
        lastUpdated={lastUpdated}
      />
    </section>
  );
}

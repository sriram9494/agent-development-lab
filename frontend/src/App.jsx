import { useEffect, useState } from "react";

const healthUrl = "/api/v1/health";

export default function App() {
  const [health, setHealth] = useState({ status: "loading" });

  useEffect(() => {
    const controller = new AbortController();

    fetch(healthUrl, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) {
          throw new Error(`Backend returned HTTP ${response.status}`);
        }
        return response.json();
      })
      .then(setHealth)
      .catch((error) => {
        if (error.name !== "AbortError") {
          setHealth({ status: "unavailable", message: error.message });
        }
      });

    return () => controller.abort();
  }, []);

  const isHealthy = health.status === "healthy";

  return (
    <main className="page">
      <section className="panel" aria-labelledby="page-title">
        <p className="eyebrow">Local development</p>
        <h1 id="page-title">Agent Development Lab</h1>
        <p className="intro">
          Frontend and FastAPI backend are packaged together in one container.
        </p>

        <div className="status" role="status" aria-live="polite">
          <span
            className={`status-indicator ${isHealthy ? "online" : ""}`}
            aria-hidden="true"
          />
          <span>
            Backend:{" "}
            {health.status === "loading"
              ? "checking..."
              : isHealthy
                ? "connected"
                : "unavailable"}
          </span>
        </div>
        {health.message && !isHealthy && health.status !== "loading" && (
          <p className="error">{health.message}</p>
        )}
        <p className="endpoint">
          Health endpoint <code>{healthUrl}</code>
        </p>
      </section>
    </main>
  );
}

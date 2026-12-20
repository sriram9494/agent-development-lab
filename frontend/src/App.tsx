import React, { useEffect, useState } from "react";

import SupportAssistant from "./pages/SupportAssistant";

const healthUrl = "/api/v1/health";

type HealthState =
  | { status: "loading"; message?: string }
  | { status: "healthy"; message?: string }
  | { status: "unavailable"; message: string };

function isHealthResponse(value: unknown): value is { status: string; message?: string } {
  return (
    typeof value === "object" &&
    value !== null &&
    "status" in value &&
    typeof value.status === "string" &&
    (!("message" in value) || typeof value.message === "string")
  );
}

const HomePage = (): React.JSX.Element => {
  const [health, setHealth] = useState<HealthState>({ status: "loading" });

  useEffect(() => {
    const controller = new AbortController();

    fetch(healthUrl, { signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`Backend returned HTTP ${response.status}`);
        }
        const result: unknown = await response.json();
        if (!isHealthResponse(result)) {
          throw new Error("Backend returned an invalid health response.");
        }
        return result;
      })
      .then((result) => {
        if (result.status === "healthy") {
          setHealth({ status: "healthy" });
        } else {
          setHealth({
            status: "unavailable",
            message: result.message ?? "Backend is not healthy.",
          });
        }
      })
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === "AbortError") {
          return;
        }
        setHealth({
          status: "unavailable",
          message:
            error instanceof Error ? error.message : "Backend is unavailable.",
        });
      });

    return () => controller.abort();
  }, []);

  const isHealthy = health.status === "healthy";

  return (
    <main className="home-page">
      <section className="home-panel" aria-labelledby="page-title">
        <p className="eyebrow">Local development</p>
        <h1 id="page-title">Agent Development Lab</h1>
        <p className="home-intro">
          Explore the lab tools or start a conversation with the support
          assistant.
        </p>

        <a className="home-chat-link" href="/chat">
          Open support chat <span aria-hidden="true">→</span>
        </a>

        <div className="home-status" role="status" aria-live="polite">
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
          <p className="home-error">{health.message}</p>
        )}
        <p className="home-endpoint">
          Health endpoint <code>{healthUrl}</code>
        </p>
      </section>
    </main>
  );
};

const NotFoundPage = (): React.JSX.Element => {
  return (
    <main className="home-page">
      <section className="home-panel" aria-labelledby="page-title">
        <p className="eyebrow">Page not found</p>
        <h1 id="page-title">That page doesn’t exist.</h1>
        <a className="home-chat-link" href="/chat">
          Go to support chat <span aria-hidden="true">→</span>
        </a>
      </section>
    </main>
  );
};

const App = (): React.JSX.Element => {
  const path = window.location.pathname.replace(/\/+$/, "") || "/";

  if (path === "/chat") {
    return <SupportAssistant />;
  }

  return path === "/" ? <HomePage /> : <NotFoundPage />;
};

export default App;

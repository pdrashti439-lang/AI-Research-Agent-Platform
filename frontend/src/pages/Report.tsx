
import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import ReactMarkdown from "react-markdown";
import { ArrowLeft, RefreshCw, XCircle } from "lucide-react";
import {
  API_BASE_URL,
  apiRequest,
  getToken,
  type ResearchTask,
} from "../services/api";

export default function Report() {
  const { taskId } = useParams();
  const [task, setTask] = useState<ResearchTask | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [cancelling, setCancelling] = useState(false);

  const loadTask = useCallback(async () => {
    if (!taskId) return;

    try {
      const data = await apiRequest<ResearchTask>(`/api/research/${taskId}`);
      setTask(data);
      setError("");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not load research task."
      );
    } finally {
      setLoading(false);
    }
  }, [taskId]);

  // Load the task once when the page opens.
  useEffect(() => {
    loadTask();
  }, [loadTask]);

  // Receive live task updates through Server-Sent Events.
  useEffect(() => {
    if (!taskId || !task || !["pending", "running"].includes(task.status)) {
      return;
    }

    const controller = new AbortController();

    async function connectToProgressStream() {
      try {
        const token = getToken();

        if (!token) {
          setError("Your login session has expired. Please log in again.");
          return;
        }

        const response = await fetch(
          `${API_BASE_URL}/api/research/${taskId}/events`,
          {
            method: "GET",
            headers: {
              Authorization: `Bearer ${token}`,
              Accept: "text/event-stream",
            },
            signal: controller.signal,
          }
        );

        if (!response.ok) {
          throw new Error(`Live progress connection failed (${response.status}).`);
        }

        if (!response.body) {
          throw new Error("Live progress stream is not available.");
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (!controller.signal.aborted) {
          const { value, done } = await reader.read();

          if (done) break;

          buffer += decoder.decode(value, { stream: true });

          const events = buffer.split(/\r?\n\r?\n/);
          buffer = events.pop() || "";

          for (const event of events) {
            const dataLine = event
              .split(/\r?\n/)
              .find((line) => line.startsWith("data:"));

            if (!dataLine) continue;

            const jsonText = dataLine.slice(5).trim();

            try {
              const update = JSON.parse(jsonText) as Partial<ResearchTask>;

              setTask((previous) =>
                previous ? { ...previous, ...update } : previous
              );

              if (
                update.status &&
                ["completed", "failed", "cancelled"].includes(update.status)
              ) {
                await reader.cancel();
                return;
              }
            } catch {
              // Ignore an invalid event and continue listening.
            }
          }
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(
            err instanceof Error
              ? err.message
              : "Could not receive live research updates."
          );
        }
      }
    }

    connectToProgressStream();

    return () => {
      controller.abort();
    };
  }, [taskId, task?.status]);

  async function cancelTask() {
    if (!taskId || !window.confirm("Cancel this research task?")) return;

    setCancelling(true);

    try {
      const updated = await apiRequest<ResearchTask>(
        `/api/research/${taskId}/cancel`,
        { method: "POST" }
      );

      setTask(updated);
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not cancel task.");
    } finally {
      setCancelling(false);
    }
  }

  const active = task && ["pending", "running"].includes(task.status);

  return (
    <div className="max-w-5xl mx-auto">
      <Link
        to="/history"
        className="inline-flex items-center gap-2 text-gray-500 mb-6"
      >
        <ArrowLeft size={17} /> Back to History
      </Link>

      {loading && (
        <p className="text-gray-500">Loading research task...</p>
      )}

      {error && <p className="text-red-600 mb-4">{error}</p>}

      {task && (
        <div className="bg-white border rounded-2xl p-7">
          <div className="flex flex-wrap justify-between gap-4">
            <div>
              <p className="text-sm text-primary font-semibold">
                RESEARCH TASK #{task.id}
              </p>

              <h1 className="text-2xl font-bold mt-2">
                {task.question}
              </h1>

              <p className="text-sm text-gray-500 mt-2 capitalize">
                {task.mode} research · {task.status.replaceAll("_", " ")}
              </p>
            </div>

            <button
              onClick={loadTask}
              className="flex items-center gap-2 border rounded-lg px-3 py-2 h-fit"
            >
              <RefreshCw size={16} /> Refresh
            </button>
          </div>

          <div className="mt-7">
            <div className="flex justify-between text-sm mb-2">
              <span className="font-medium">Research Progress</span>
              <span>{task.progress}%</span>
            </div>

            <div className="bg-gray-100 rounded-full h-3 overflow-hidden">
              <div
                className="bg-primary h-3 rounded-full transition-all"
                style={{
                  width: `${task.progress}%`,
                }}
              />
            </div>
          </div>

          {active && (
            <div className="mt-5 flex flex-wrap items-center justify-between gap-3">
              <p className="text-sm text-gray-500">
                Your AI agent is working. Live progress updates are enabled.
              </p>

              <button
                onClick={cancelTask}
                disabled={cancelling}
                className="flex items-center gap-2 text-red-600 border border-red-200 rounded-lg px-3 py-2 disabled:opacity-50"
              >
                <XCircle size={16} />
                {cancelling ? "Cancelling..." : "Cancel Research"}
              </button>
            </div>
          )}

          {task.status === "failed" && (
            <p className="mt-5 text-red-600">
              Research failed:{" "}
              {task.error_message || "An unexpected error occurred."}
            </p>
          )}

          {task.status === "cancelled" && (
            <p className="mt-5 text-orange-600">
              This research task was cancelled.
            </p>
          )}

          {task.status === "completed" && task.result_markdown && (
            <div className="border-t mt-8 pt-7">
              <h2 className="text-xl font-bold mb-5">
                Generated Research Report
              </h2>

              <article className="prose prose-slate max-w-none">
                <ReactMarkdown>{task.result_markdown}</ReactMarkdown>
              </article>
            </div>
          )}
        </div>
      )}
    </div>
  );
}


import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Clock, Search, RefreshCw } from "lucide-react";
import { apiRequest, type ResearchTask } from "../services/api";

export default function History() {
  const [tasks, setTasks] = useState<ResearchTask[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadTasks() {
    try {
      const data = await apiRequest<ResearchTask[]>("/api/research");
      setTasks(data);
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load history.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadTasks();
  }, []);

  return (
    <div className="max-w-7xl mx-auto">
      <div className="flex justify-between items-center mb-8">
        <div>
          <p className="text-sm font-semibold text-primary mb-2">YOUR WORKSPACE</p>
          <h1 className="text-3xl font-bold">Research History</h1>
          <p className="text-gray-500 mt-2">Your previous research projects.</p>
        </div>
        <button onClick={loadTasks} className="flex gap-2 items-center border bg-white rounded-lg px-4 py-2">
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {loading && <p className="text-gray-500">Loading research history...</p>}
      {error && <p className="text-red-600">{error}</p>}

      {!loading && !error && tasks.length === 0 && (
        <div className="bg-white border rounded-2xl p-12 text-center">
          <Clock size={30} className="mx-auto text-primary mb-4" />
          <h2 className="text-xl font-bold mb-2">No research history yet</h2>
          <p className="text-gray-500 mb-6">Start your first research project.</p>
          <Link to="/research/new" className="inline-flex items-center gap-2 bg-primary text-white px-5 py-3 rounded-lg">
            <Search size={18} /> Start Research
          </Link>
        </div>
      )}

      <div className="space-y-4">
        {tasks.map((task) => (
          <Link
            key={task.id}
            to={`/report/${task.id}`}
            className="block bg-white border rounded-xl p-5 hover:border-indigo-300"
          >
            <div className="flex flex-wrap justify-between gap-3">
              <div className="flex-1 min-w-0">
                <h2 className="font-semibold">{task.question}</h2>
                <p className="text-sm text-gray-500 mt-2">
                  Task #{task.id} · {task.mode} research · {new Date(task.created_at).toLocaleString()}
                </p>
              </div>
              <span className="text-sm font-medium capitalize">{task.status.replaceAll("_", " ")}</span>
            </div>
            <div className="mt-4 bg-gray-100 rounded-full h-2 overflow-hidden">
              <div className="bg-primary h-2 rounded-full" style={{ width: `${task.progress}%` }} />
            </div>
            <p className="text-xs text-gray-500 mt-2">{task.progress}% complete</p>
          </Link>
        ))}
      </div>
    </div>
  );
}

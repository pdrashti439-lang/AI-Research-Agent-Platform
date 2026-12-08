
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Search, FileText, Clock, CheckCircle, ArrowRight } from "lucide-react";
import { apiRequest, type ResearchTask } from "../services/api";

export default function Dashboard() {
  const [tasks, setTasks] = useState<ResearchTask[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest<ResearchTask[]>("/api/research")
      .then(setTasks)
      .catch((err) => setError(err instanceof Error ? err.message : "Could not load dashboard."));
  }, []);

  const stats = [
    { label: "Total Research", value: tasks.length, icon: Search },
    { label: "Completed", value: tasks.filter(t => t.status === "completed").length, icon: CheckCircle },
    { label: "In Progress", value: tasks.filter(t => ["pending", "running"].includes(t.status)).length, icon: Clock },
    { label: "Reports Generated", value: tasks.filter(t => t.status === "completed" && !!t.result_markdown).length, icon: FileText },
  ];

  return (
    <div className="max-w-7xl mx-auto">
      <div className="mb-8">
        <p className="text-sm text-primary font-semibold mb-2">RESEARCH WORKSPACE</p>
        <h1 className="text-3xl font-bold text-dark">Welcome to ResearchAI</h1>
        <p className="text-gray-500 mt-2">Research smarter with your AI-powered research assistant.</p>
      </div>

      {error && <p className="text-red-600 mb-4">{error}</p>}

      <div className="grid sm:grid-cols-2 xl:grid-cols-4 gap-5 mb-8">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <div key={stat.label} className="bg-white rounded-xl border p-5">
              <div className="flex justify-between">
                <p className="text-gray-500 text-sm">{stat.label}</p>
                <Icon className="text-primary" size={21} />
              </div>
              <h2 className="text-3xl font-bold mt-4">{stat.value}</h2>
            </div>
          );
        })}
      </div>

      <div className="bg-white border rounded-2xl p-8 mb-8">
        <div className="max-w-2xl">
          <div className="bg-indigo-50 text-primary w-12 h-12 flex items-center justify-center rounded-xl mb-5">
            <Search size={25} />
          </div>
          <h2 className="text-2xl font-bold mb-3">Start a new research project</h2>
          <p className="text-gray-500 mb-6">
            Enter a research topic and let the AI agent search information,
            analyze findings and generate a structured research report.
          </p>
          <Link to="/research/new" className="inline-flex items-center gap-2 bg-primary text-white px-5 py-3 rounded-lg">
            Start Research <ArrowRight size={18} />
          </Link>
        </div>
      </div>

      <div className="bg-white border rounded-xl p-6">
        <div className="flex justify-between items-center mb-4">
          <h2 className="font-bold text-lg">Your Research Activity</h2>
          <Link to="/history" className="text-primary text-sm">View All</Link>
        </div>

        {tasks.length === 0 ? (
          <p className="text-gray-500 text-sm">No research activity yet. Start your first research project.</p>
        ) : (
          <div className="space-y-4">
            {tasks.slice(0, 5).map((task) => (
              <Link key={task.id} to={`/report/${task.id}`} className="block border-b last:border-0 pb-3">
                <p className="font-medium">{task.question}</p>
                <p className="text-sm text-gray-500 mt-1">
                  Task #{task.id} · {task.status} · {task.progress}%
                </p>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

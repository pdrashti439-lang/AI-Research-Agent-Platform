
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Search, Sparkles } from "lucide-react";
import { apiRequest, type ResearchTask } from "../services/api";

export default function NewResearch() {
  const navigate = useNavigate();
  const [question, setQuestion] = useState("");
  const [mode, setMode] = useState<"quick" | "deep">("quick");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");

    if (question.trim().length < 10) {
      setError("Please enter at least 10 characters.");
      return;
    }

    setLoading(true);

    try {
      const task = await apiRequest<ResearchTask>("/api/research", {
        method: "POST",
        body: JSON.stringify({
          question: question.trim(),
          mode,
        }),
      });

      navigate(`/report/${task.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not start research.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <p className="text-sm font-semibold text-primary mb-2">AI RESEARCH AGENT</p>
        <h1 className="text-3xl font-bold">Start New Research</h1>
        <p className="text-gray-500 mt-2">
          Enter a research question and let your AI agent investigate it.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="bg-white border rounded-2xl p-7 space-y-6">
        <div>
          <label className="block font-semibold mb-2">Research Question</label>
          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            rows={6}
            maxLength={2000}
            required
            placeholder="Example: How is artificial intelligence transforming healthcare?"
            className="w-full border rounded-xl p-4 outline-none focus:ring-2 focus:ring-indigo-200 resize-y"
          />
          <p className="text-xs text-gray-400 text-right mt-2">
            {question.length}/2000 characters
          </p>
        </div>

        <div>
          <label className="block font-semibold mb-3">Research Mode</label>
          <div className="grid md:grid-cols-2 gap-4">
            <button
              type="button"
              onClick={() => setMode("quick")}
              className={`text-left border rounded-xl p-5 ${mode === "quick" ? "border-primary bg-indigo-50" : "hover:bg-gray-50"}`}
            >
              <h3 className="font-bold mb-2">Quick Research</h3>
              <p className="text-sm text-gray-500">A shorter research process with key findings.</p>
            </button>

            <button
              type="button"
              onClick={() => setMode("deep")}
              className={`text-left border rounded-xl p-5 ${mode === "deep" ? "border-primary bg-indigo-50" : "hover:bg-gray-50"}`}
            >
              <h3 className="font-bold mb-2">Deep Research</h3>
              <p className="text-sm text-gray-500">More research steps and broader analysis.</p>
            </button>
          </div>
        </div>

        {error && <p className="text-sm text-red-600">{error}</p>}

        <div className="flex items-center justify-between border-t pt-5">
          <span className="text-sm text-gray-500">Selected: {mode} research</span>
          <button
            type="submit"
            disabled={loading}
            className="flex items-center gap-2 bg-primary text-white px-6 py-3 rounded-lg disabled:opacity-50"
          >
            <Sparkles size={18} />
            {loading ? "Submitting..." : "Start Research"}
            <Search size={17} />
          </button>
        </div>
      </form>
    </div>
  );
}

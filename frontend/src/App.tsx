
import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from "react-router-dom";

import Layout from "./components/Layout";
import ProtectedRoute from "./components/ProtectedRoute";

import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import NewResearch from "./pages/NewResearch";
import History from "./pages/History";
import Report from "./pages/Report";
import Documents from "./pages/Documents";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        <Route element={<ProtectedRoute />}>
          <Route element={<Layout />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/research/new" element={<NewResearch />} />
            <Route path="/history" element={<History />} />
            <Route path="/report/:taskId" element={<Report />} />
            <Route path="/documents" element={<Documents />} />
          </Route>
        </Route>

        {/* Always open Login when the website starts */}
        <Route path="/" element={<Navigate to="/login" replace />} />

        {/* Unknown URLs also return to Login */}
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;


import { NavLink, useNavigate } from "react-router-dom";

import {
  LayoutDashboard,
  Search,
  History,
  FileText,
  LogOut,
  Brain
} from "lucide-react";

import { clearToken } from "../services/api";

const links = [
  {
    to: "/dashboard",
    label: "Dashboard",
    icon: LayoutDashboard
  },
  {
    to: "/research/new",
    label: "New Research",
    icon: Search
  },
  {
    to: "/history",
    label: "Research History",
    icon: History
  },
  {
    to: "/documents",
    label: "Documents",
    icon: FileText
  }
];

export default function Sidebar() {
  const navigate = useNavigate();

  function handleLogout() {
    clearToken();
    navigate("/login");
  }

  return (
    <aside className="w-64 min-h-screen shrink-0 bg-white border-r border-gray-200 flex flex-col p-5">

      <div className="flex items-center gap-3 mb-10 px-2">
        <div className="w-10 h-10 rounded-xl bg-primary flex items-center justify-center">
          <Brain size={23} className="text-white" />
        </div>

        <div>
          <h1 className="font-bold text-gray-900">
            Research AI
          </h1>

          <p className="text-xs text-gray-500">
            Research Agent Platform
          </p>
        </div>
      </div>

      <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider px-3 mb-3">
        Workspace
      </p>

      <nav className="space-y-2 flex-1">
        {links.map((link) => {
          const Icon = link.icon;

          return (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition ${
                  isActive
                    ? "bg-indigo-50 text-primary"
                    : "text-gray-600 hover:bg-gray-50"
                }`
              }
            >
              <Icon size={19} />
              {link.label}
            </NavLink>
          );
        })}
      </nav>

      <div className="border-t border-gray-200 pt-4">
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium text-gray-600 hover:bg-red-50 hover:text-red-600 w-full"
        >
          <LogOut size={19} />
          Logout
        </button>
      </div>

    </aside>
  );
}

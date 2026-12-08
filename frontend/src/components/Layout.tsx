
import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";

export default function Layout() {
  return (
    <div className="min-h-screen flex bg-background">
      <Sidebar />

      <main className="flex-1 min-w-0 p-6 md:p-8 overflow-x-hidden">
        <Outlet />
      </main>
    </div>
  );
}

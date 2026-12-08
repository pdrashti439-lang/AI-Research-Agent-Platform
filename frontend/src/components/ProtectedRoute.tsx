
import { useEffect, useState } from "react";
import { Navigate, Outlet } from "react-router-dom";
import { apiRequest, getToken } from "../services/api";

type AuthStatus = "checking" | "authenticated" | "unauthenticated" | "error";

export default function ProtectedRoute() {
  const [status, setStatus] = useState<AuthStatus>("checking");
  const [errorMessage, setErrorMessage] = useState("");

  useEffect(() => {
    let active = true;

    function handleUnauthorized() {
      if (active) {
        setStatus("unauthenticated");
      }
    }

    window.addEventListener("auth:unauthorized", handleUnauthorized);

    async function verifyToken() {
      const token = getToken();

      if (!token) {
        if (active) setStatus("unauthenticated");
        return;
      }

      try {
        await apiRequest("/api/auth/me");

        if (active) {
          setStatus("authenticated");
        }
      } catch (error) {
        if (!active) return;

        if (!getToken()) {
          setStatus("unauthenticated");
        } else {
          setErrorMessage(
            error instanceof Error
              ? error.message
              : "Could not verify your login."
          );
          setStatus("error");
        }
      }
    }

    verifyToken();

    return () => {
      active = false;
      window.removeEventListener(
        "auth:unauthorized",
        handleUnauthorized
      );
    };
  }, []);

  if (status === "checking") {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-gray-600">Checking your login...</p>
      </div>
    );
  }

  if (status === "unauthenticated") {
    return <Navigate to="/login" replace />;
  }

  if (status === "error") {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center gap-4">
        <p className="text-red-600">{errorMessage}</p>
        <button
          onClick={() => window.location.reload()}
          className="bg-primary text-white px-5 py-2 rounded-lg"
        >
          Try Again
        </button>
      </div>
    );
  }

  return <Outlet />;
}

import { useEffect, useState } from "react";
import { Activity, Menu, Mic, X } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";

import { getHealth } from "../services/api";
import Sidebar from "./Sidebar";

export default function Navbar() {
  const [online, setOnline] = useState(null);
  const [menuOpen, setMenuOpen] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    let active = true;

    getHealth()
      .then((health) => {
        if (active) setOnline(health.status === "healthy");
      })
      .catch(() => {
        if (active) setOnline(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const closeMenu = () => setMenuOpen(false);

  return (
    <header className="sticky top-0 z-50 border-b border-gray-200/80 bg-white/90 backdrop-blur-xl">
      <div className="mx-auto flex h-16 max-w-[1440px] items-center justify-between gap-3 px-4 sm:px-8">
        <Link
          to="/"
          className="flex shrink-0 items-center gap-2.5 text-[#111318]"
          onClick={closeMenu}
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-full bg-[#111318] text-violet-300">
            <Activity size={17} />
          </span>
          <span>
            <span className="block text-sm font-bold leading-none tracking-tight">
              CARDIOGRAPH <span className="font-light text-gray-500">AI</span>
            </span>
            <span className="mt-1 hidden text-[9px] uppercase tracking-[0.18em] text-gray-400 sm:block">
              Cardiometabolic Workspace
            </span>
          </span>
        </Link>

        <Sidebar className="hidden items-center rounded-full border border-gray-200 bg-[#F6F7F9] p-1 md:flex" />

        <div className="flex shrink-0 items-center gap-2">
          <span
            className={`hidden items-center gap-2 rounded-full border px-3 py-1.5 text-xs font-medium sm:flex ${
              online === true
                ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                : online === false
                  ? "border-amber-200 bg-amber-50 text-amber-700"
                  : "border-gray-200 bg-gray-50 text-gray-500"
            }`}
          >
            <span
              className={`h-2 w-2 rounded-full ${
                online === true
                  ? "bg-emerald-500"
                  : online === false
                    ? "bg-amber-500"
                    : "bg-gray-400"
              }`}
            />
            {online === true
              ? "Backend connected"
              : online === false
                ? "Backend unavailable"
                : "Checking backend"}
          </span>
          <button
            type="button"
            aria-label="Open voice assistant"
            onClick={() => navigate("/chat")}
            className="flex h-9 w-9 items-center justify-center rounded-full border border-gray-200 transition hover:border-violet-400 hover:bg-violet-50"
          >
            <Mic size={16} />
          </button>
          <button
            type="button"
            aria-label={menuOpen ? "Close menu" : "Open menu"}
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen((open) => !open)}
            className="flex h-9 w-9 items-center justify-center rounded-full border border-gray-200 md:hidden"
          >
            {menuOpen ? <X size={16} /> : <Menu size={16} />}
          </button>
        </div>
      </div>

      {menuOpen && (
        <Sidebar
          className="flex flex-wrap justify-center gap-1 border-t border-gray-100 bg-white px-3 py-3 md:hidden"
          onNavigate={closeMenu}
        />
      )}
    </header>
  );
}

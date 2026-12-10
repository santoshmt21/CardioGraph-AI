import { Outlet } from "react-router-dom";

import Navbar from "../components/Navbar";

export default function WorkspaceLayout() {
  return (
    <div className="min-h-screen bg-white text-[#111318]">
      <Navbar />
      <main className="mx-auto min-h-[calc(100vh-9rem)] max-w-[1440px] px-4 py-8 sm:px-8 lg:px-12">
        <Outlet />
      </main>
      <footer className="mx-auto flex max-w-[1440px] flex-col gap-2 border-t border-gray-200 px-6 py-6 text-xs text-gray-400 sm:flex-row sm:items-center sm:justify-between sm:px-12">
        <div className="flex items-center gap-2">
          <span className="font-semibold text-[#111318]">CARDIOGRAPH AI</span>
          <span>·</span>
          <span>Cardiometabolic Research Workspace</span>
        </div>
        <span>Educational research prototype · MedlinePlus &amp; openFDA evidence</span>
      </footer>
    </div>
  );
}

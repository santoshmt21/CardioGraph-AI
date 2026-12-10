import { NavLink } from "react-router-dom";

const links = [
  { to: "/", label: "Overview", end: true },
  { to: "/dashboard", label: "Dashboard" },
  { to: "/chat", label: "AI Assistant", assistant: true },
  { to: "/graph", label: "Graph Explorer" },
  { to: "/evaluation", label: "Evaluation" },
  { to: "/about", label: "About" },
];

export default function Sidebar({ className = "", onNavigate }) {
  return (
    <nav aria-label="Workspace views" className={className}>
      {links.map(({ to, label, end, assistant }) => (
        <NavLink
          key={to}
          to={to}
          end={end}
          onClick={onNavigate}
          className={({ isActive }) =>
            `flex items-center justify-center gap-1.5 whitespace-nowrap rounded-full px-3 py-2 text-xs font-medium transition sm:px-4 ${
              isActive
                ? "bg-[#111318] text-white shadow-sm"
                : "text-gray-600 hover:text-[#111318]"
            }`
          }
        >
          {label}
          {assistant && <span className="h-1.5 w-1.5 rounded-full bg-[#635BFF]" />}
        </NavLink>
      ))}
    </nav>
  );
}

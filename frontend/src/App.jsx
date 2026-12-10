import { lazy, Suspense } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import LoadingIndicator from "./components/LoadingIndicator";
import WorkspaceLayout from "./layouts/WorkspaceLayout";

const About = lazy(() => import("./pages/About"));
const Chat = lazy(() => import("./pages/Chat"));
const Dashboard = lazy(() => import("./pages/Dashboard"));
const Evaluation = lazy(() => import("./pages/Evaluation"));
const GraphExplorer = lazy(() => import("./pages/GraphExplorer"));
const Overview = lazy(() => import("./pages/Overview"));

export default function App() {
  return (
    <BrowserRouter>
      <Suspense fallback={<LoadingIndicator text="Loading workspace…" />}>
        <Routes>
          <Route element={<WorkspaceLayout />}>
            <Route index element={<Overview />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="chat" element={<Chat />} />
            <Route path="graph" element={<GraphExplorer />} />
            <Route path="evaluation" element={<Evaluation />} />
            <Route path="about" element={<About />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </Suspense>
    </BrowserRouter>
  );
}

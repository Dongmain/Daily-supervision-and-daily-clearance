import { Navigate, Route, Routes } from "react-router-dom";
import { ShellLayout } from "./layouts/ShellLayout";
import { HomePage } from "./pages/HomePage";
import { ReportVerifyPage } from "./pages/ReportVerifyPage";
import { ScoreboardPage } from "./pages/ScoreboardPage";
import { TaskGenerationPage } from "./pages/TaskGenerationPage";

export default function App() {
  return (
    <Routes>
      <Route element={<ShellLayout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/task-generation" element={<TaskGenerationPage />} />
        <Route path="/report-verify" element={<ReportVerifyPage />} />
        <Route path="/scoreboard" element={<ScoreboardPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}


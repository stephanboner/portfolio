import { Routes, Route } from "react-router";

import ProjectOverview from "./pages/ProjectOverview";
import ProjectDetailPage from "./pages/ProjectDetailPage";


export default function App() {
  return (
    <main>
      <h1>Stephan Boner – Portfolio</h1>

      <Routes>
        <Route
          path="/"
          element={<ProjectOverview />}
        />
        <Route
          path="/projects/:projectId"
          element={<ProjectDetailPage />}
        />
        <Route
          path="*"
          element={<p>Page not found</p>}
        />
      </Routes>
    </main>
  )
}
import { Routes, Route } from "react-router";

import Header from "./components/Header"
import HomePage from "./pages/HomePage";
import ProjectDetailPage from "./pages/ProjectDetailPage";


export default function App() {
  return (
    <>  
      <Header/>
      <main>
        <Routes>
          <Route
            path="/"
            element={<HomePage />}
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
    </>
  )
}
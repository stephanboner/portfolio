import { useState, useEffect } from "react";
import type { ProjectSummary } from "./types/project";
import { getProjects } from "./api/projects";

import ProjectCard from './components/ProjectCard'


export default function App() {
  const [search, setSearch] = useState("");
  const [projects, setProjects] = useState<ProjectSummary[]>([]);

  useEffect(() => {
    const controller = new AbortController();
    const timer = setTimeout(() => {
      getProjects({ search: search }, controller.signal)
        .then(data => { //additional check if fetch run successfully but got aborted later, e.g. while processing the answer
          if (!controller.signal.aborted) {
            setProjects(data);
          }
        })
        .catch(error => {
          if (!controller.signal.aborted) {
            console.error(error);
          }
        });
    }, 300); // Debounce for 300ms
    return () => clearTimeout(timer);
  }, [search]);

  return (
    <main>
            <h1>Stephan Boner – Portfolio</h1>

            <input
                type="text"
                placeholder="Search projects..."
                value={search}
                onChange={event => setSearch(event.target.value)}
            />

            <button onClick={() => setSearch("")}>Clear Search</button>

            {projects.map(project => (
                <ProjectCard project={project} key={project.id}/>
            ))}

        </main>
  )
}
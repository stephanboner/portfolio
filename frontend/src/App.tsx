import { useState, useEffect } from "react";
import type { ProjectSummary } from "./types/project";
import { getProjects } from "./api/projects";

import ProjectCard from './components/ProjectCard'


export default function App() {
  const [search, setSearch] = useState("");
  const [projects, setProjects] = useState<ProjectSummary[]>([]);

  useEffect(() => {
        getProjects()
        .then(setProjects)
        .catch(console.error);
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

            {projects.filter(project => 
                project.name.toLowerCase().includes(search.toLowerCase()) ||
                project.description.toLowerCase().includes(search.toLowerCase()) ||
                project.tags.some(tag => tag.toLowerCase().includes(search.toLowerCase()))
            ).map(project => (
                <ProjectCard project={project} key={project.id}/>
            ))}

        </main>
  )
}
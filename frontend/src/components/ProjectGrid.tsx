
import type { ProjectSummary } from "../types/project";
import ProjectCard from './ProjectCard'

interface ProjectGridProps {
    projects: ProjectSummary[];
}

export default function ProjectGrid({ projects }: ProjectGridProps) {
    return (
        <div>
            {projects.map(project => (
                <ProjectCard project={project} key={project.id}/>
            ))
            }
        </div>
    );
}
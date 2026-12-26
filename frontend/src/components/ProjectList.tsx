import styles from "./ProjectList.module.css";

import type { ProjectSummary } from "../types/project";
import ProjectCard from './ProjectCard'


interface ProjectListProps {
    projects: ProjectSummary[];
}

export default function ProjectList({ projects }: ProjectListProps) {
    return (
        <ul className={styles.list}>
            {projects.map(project => (
                <li key={project.id}>
                    <ProjectCard project={project} />
                </li>
            ))
            }
        </ul>
    );
}
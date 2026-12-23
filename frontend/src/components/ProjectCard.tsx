import styles from "./ProjectCard.module.css";

import type { ProjectSummary } from "../types/project";

import { Link, useLocation } from "react-router";
import BadgeList from "./BadgeList";

interface ProjectCardProps {
    project: ProjectSummary;
}

export default function ProjectCard({ project }: ProjectCardProps) {
    const location = useLocation()
    return (
        <article className={styles.card}>
            <h3 className={styles.title}>{project.name}</h3>
            <p className={styles.description}>{project.description}</p>
            {project.organisation && 
                <p className={styles.organisation}>{project.organisation}</p>
            }
            <BadgeList items={project.tags} variant="tag" />
            <Link to={`/projects/${project.id}${location.search}`}>View Details</Link>
        </article>
    );
}

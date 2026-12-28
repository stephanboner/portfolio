import styles from "./ProjectCard.module.css";

import type { ProjectSummary } from "../types/project";

import { Link, useLocation } from "react-router";
import BadgeList from "./BadgeList";
import ProjectThumbnail from "./ProjectThumbnail";

interface ProjectCardProps {
    project: ProjectSummary;
}

export default function ProjectCard({ project }: ProjectCardProps) {
    const location = useLocation()
    return (
        <article className={styles.card}>
            <Link to={`/projects/${project.id}${location.search}`}>
                <ProjectThumbnail
                    key={project.cover_image?.blob_path}
                    image={project.cover_image}
                    name={project.name} />
                <div className={styles.content}>
                    <h3 className={styles.title}>{project.name}</h3>
                    <p className={styles.description}>{project.short_description ?? project.description}</p>
                    {(project.role || project.organisation) &&
                        <p className={styles.organisation}>{[project.role, project.organisation].filter(Boolean).join(" | ")}</p>
                    }
                </div>
                <div className={styles.metadata}>
                    <BadgeList
                        items={project.technologies}
                        variant="technology"
                        maxItems={3} />
                </div>
                <div className={styles.arrow} aria-hidden="true">
                    ↗
                </div>

            </Link>
        </article>
    );
}

import type { ProjectSummary } from "../types/project";

import { Link } from "react-router";
import BadgeList from "./BadgeList";

interface ProjectCardProps {
    project: ProjectSummary;
}

export default function ProjectCard({ project }: ProjectCardProps) {
    return (
        <article>
            <h2>{project.name}</h2>
            <p>{project.description}</p>
            <p>{project.organisation}</p>
            <BadgeList items={project.tags} variant="tag" />
            <Link to={`/projects/${project.id}`}>View Details</Link>
        </article>
    );
}

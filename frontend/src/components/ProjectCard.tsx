import type { ProjectSummary } from "../types/project";

import { Link, useLocation } from "react-router";
import BadgeList from "./BadgeList";

interface ProjectCardProps {
    project: ProjectSummary;
}

export default function ProjectCard({ project }: ProjectCardProps) {
    const location = useLocation()
    return (
        <article>
            <h2>{project.name}</h2>
            <p>{project.description}</p>
            <p>{project.organisation}</p>
            <BadgeList items={project.tags} variant="tag" />
            <Link to={`/projects/${project.id}${location.search}`}>View Details</Link>
        </article>
    );
}

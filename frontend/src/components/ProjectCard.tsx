import type { ProjectSummary } from "../types/project";

import { Link } from "react-router";

interface ProjectCardProps {
    project: ProjectSummary;
}

export default function ProjectCard(props: ProjectCardProps) {
    return (
        <article>
            <h2>{props.project.name}</h2>
            <p>{props.project.description}</p>
            <p>{props.project.organisation}</p>
            <p>Tags: {props.project.tags.join(", ")}</p>
            <Link to={`/projects/${props.project.id}`}>View Details</Link>
        </article>
    );
}

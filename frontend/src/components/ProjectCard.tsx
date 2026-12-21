import type { ProjectSummary } from "../types/project";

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
        </article>
    );
}

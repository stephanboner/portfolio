import { useState, useEffect } from "react";
import { Link, useParams, useLocation } from "react-router";

import type { ProjectDetail } from "../types/project";
import { getProject } from "../api/projects";
import ProjectPeriod from "../components/ProjectPeriod";
import ProjectImage from "../components/ProjectImage";
import BadgeList from "../components/BadgeList";

export default function ProjectDetailPage() {
    const { projectId } = useParams();

    return <ProjectDetailContent key={projectId} />;
}

function ProjectDetailContent() {
    const { projectId } = useParams();
    const id = Number(projectId);

    const [project, setProject] = useState<ProjectDetail | null>(null);
    const [error, setError] = useState<string | null>(null);

    const isValidId = Number.isSafeInteger(id) && id > 0;

    useEffect(() => {
        if (!isValidId) {
            return;
        }

        const controller = new AbortController();

        getProject(id, controller.signal)
            .then(data => {
                if (!controller.signal.aborted) {
                    setProject(data);
                }
            })
            .catch(error => {
                if (!controller.signal.aborted) {
                    console.error(error);
                    setError("Could not load project.");
                }
            });

        return () => controller.abort();
    }, [id, isValidId]);

    const location = useLocation()
    const linkBack = `/${location.search}`

    if (!isValidId) {
        return (
            <section>
                <h2>Project not found</h2>
                <Link to={linkBack}>Back to Overview</Link>
            </section>
        );
    }

    if (error) {
        return (
            <section>
                <h2>{error}</h2>
                <Link to={linkBack}>Back to Overview</Link>
            </section>
        );
    }

    if (project === null) {
        return <p>Loading project...</p>;
    }

    return (
        <section>
            <h2>{project.name}</h2>
            <p>{project.description}</p>
            {project.cover_image?.blob_path && (
                <ProjectImage image={project.cover_image} />
            )}
            {project.organisation && (
                <p>Organisation: {project.organisation}</p>
            )}
            <BadgeList items={project.tags} variant="tag" />
            <BadgeList items={project.technologies} variant="technology" />
            <BadgeList items={project.skills} variant="skill" />
            <ProjectPeriod start_date={project.start_date} end_date={project.end_date} />
            {project.links.map((link, index) => (
                <p key={index}>
                    <a href={link.url} target="_blank" rel="noopener noreferrer">
                        {link.description}
                    </a>
                </p>
            ))}
            <Link to={linkBack}>Back to Overview</Link>
        </section>
    );
}
import { useState, useEffect } from "react";
import { Link, useParams } from "react-router";

import type { ProjectDetail } from "../types/project";
import { getProject } from "../api/projects";

export default function ProjectDetailPage() {
    const { projectId } = useParams();
    const id = Number(projectId);
    const [project, setProject] = useState<ProjectDetail | null>(null);

    useEffect(() => {
        const controller = new AbortController();
        getProject(id , controller.signal)
            .then(data => {
                if (!controller.signal.aborted) {
                    setProject(data);
                }
            })
            .catch(error => {
                if (!controller.signal.aborted) {
                    console.error(error);
                }
            });
        return () => controller.abort();
    }, [id]);

    if (Number.isNaN(id) || !Number.isSafeInteger(id)) {
        return (
            <section>
                <h2>Project not found</h2>
                <Link to="/">Back to Overview</Link>
            </section>
        );
    }

    if (project === null) {
        return <p>Loading project...</p>;
    }

    const formatter = new Intl.DateTimeFormat("en-GB", {month: "long",
        year: "numeric",
        timeZone: "UTC"
    });

    return (
        <section>
            <h2>{project?.name}</h2>
            <p>{project.description}</p>
            {/* <img src={`${import.meta.env.VITE_IMAGE_BASE_URL}/stephan_quadratisch_komprimiert.jpg`}
                alt={project.images[0].alt_text ?? project.images[0].title ?? ""} height="20px"/> */}
            <p>Organisation: {project.organisation}</p>
            <p>Tags: {project.tags.join(", ")}</p>
            <p>Technologies: {project.technologies.join(", ")}</p>
            <p>Skills: {project.skills.join(", ")}</p>
            <p>Timeframe: {formatter.format(new Date(project.start_date))} - {project.end_date ? formatter.format(new Date(project.end_date)) : "Present"}</p>
            {project.links.map((link, index) => (
                <p key={index}>
                    <a href={link.url} target="_blank" rel="noopener noreferrer">
                        {link.description}
                    </a>
                </p>
            ))}
            <Link to="/">Back to Overview</Link>
        </section>
    );
}
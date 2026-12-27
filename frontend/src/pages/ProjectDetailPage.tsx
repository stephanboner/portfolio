import { useState, useEffect } from "react";
import { Link, useParams, useLocation } from "react-router";

import type { ImageResponse, ProjectDetail } from "../types/project";
import { getProject } from "../api/projects";
import ProjectPeriod from "../components/ProjectPeriod";
import ProjectImage from "../components/ProjectImage";
import BadgeList from "../components/BadgeList";
import styles from "./ProjectDetailPage.module.css";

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

    const location = useLocation();
    const linkBack = `/${location.search}`;
    const backLink = (
        <Link className={styles.back} to={linkBack}>
            <span aria-hidden="true">←</span> Back to projects
        </Link>
    );

    if (!isValidId || error || !project) {
        return (
            <section className={styles.page}>
                {backLink}
                {!isValidId ? <h1>Project not found</h1>
                    : error ? <p role="alert">{error}</p>
                        : <p role="status">Loading project…</p>}
            </section>
        );
    }

    const images = project.images.length > 0
        ? project.images
        : project.cover_image ? [project.cover_image] : [];
    const summary = project.short_description?.trim() === project.description.trim()
        ? undefined : project.short_description?.trim();

    const role = project.role;
    const links = project.links.filter(link => /^https?:\/\//i.test(link.url));

    return (
        <article className={styles.page}>
            {backLink}
            <header className={styles.header}>
                <h1>{project.name}<span aria-hidden="true">.</span></h1>
                {summary && <p>{summary}</p>}
            </header>

            <div className={styles.layout}>
                <div className={styles.main}>
                    {project.description.trim() && (
                        <p className={styles.description}>{project.description}</p>
                    )}
                    {images.length > 0 && <ProjectGallery images={images} />}
                </div>

                <aside className={styles.details} aria-label="Project details">
                    {role && <div><h2>My role</h2><p>{role}</p></div>}
                    {project.organisation && (
                        <div><h2>Organisation</h2><p>{project.organisation}</p></div>
                    )}
                    <div>
                        <h2>Period</h2>
                        <ProjectPeriod start_date={project.start_date} end_date={project.end_date} />
                    </div>
                    {project.technologies.length > 0 && (
                        <div>
                            <h2>Technologies</h2>
                            <BadgeList items={project.technologies} variant="technology" />
                        </div>
                    )}
                    {project.skills.length > 0 && (
                        <div>
                            <h2>Skills</h2>
                            <BadgeList items={project.skills} variant="skill" />
                        </div>
                    )}
                    {project.tags.length > 0 && (
                        <div>
                            <h2>Tags</h2>
                            <BadgeList items={project.tags} variant="tag" />
                        </div>
                    )}
                    {links.length > 0 && (
                        <div className={styles.links}>
                            <h2>Links</h2>
                            {links.map(link => (
                                <a key={link.url} href={link.url} target="_blank" rel="noopener noreferrer">
                                    {link.description || link.url} <span aria-hidden="true">↗</span>
                                </a>
                            ))}
                        </div>
                    )}
                </aside>
            </div>
        </article>
    );
}

function ProjectGallery({ images }: { images: ImageResponse[] }) {
    const [selectedIndex, setSelectedIndex] = useState(0);
    const selectedImage = images[selectedIndex];

    return (
        <figure className={styles.gallery}>
            <ProjectImage key={selectedImage.blob_path} image={selectedImage} />
            <figcaption className={styles.caption}>
                <span aria-live="polite" aria-atomic="true">
                    {images.length > 1 && (
                        <div>
                            <span className={styles.imageNumber}>{`${selectedIndex + 1} / ${images.length}  ·`}
                            </span>
                            <span>{selectedImage.title}</span>
                        </div>
                    )}
                </span>
                {images.length > 1 && (
                    <div>
                        <button type="button" aria-label="Previous image"
                            onClick={() => setSelectedIndex((selectedIndex + images.length - 1) % images.length)}>
                            ←
                        </button>
                        <button type="button" aria-label="Next image"
                            onClick={() => setSelectedIndex((selectedIndex + 1) % images.length)}>
                            →
                        </button>
                    </div>
                )}
            </figcaption>
        </figure>
    );
}
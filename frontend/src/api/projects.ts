import type { ProjectSummary, ProjectFilters, ProjectDetail } from "../types/project";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export async function getProjects(filters: ProjectFilters = {}, signal?: AbortSignal): Promise<ProjectSummary[]> {

    const params = new URLSearchParams();
    if (filters.collection) {
        params.set("collection", filters.collection);
    }
    if (filters.search) {
        params.append("search", filters.search);
    }
    if (filters.tags) {
        filters.tags.forEach(tag => params.append("tags", tag));
    }
    if (filters.technologies) {
        filters.technologies.forEach(tech => params.append("technologies", tech));
    }
    if (filters.skills) {
        filters.skills.forEach(skill => params.append("skills", skill));
    }

    const response = await fetch(
        `${API_BASE_URL}/projects?${params.toString()}`,
        { signal: signal }
    );

    if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
    }

    return await response.json();
}

export async function getProject(
    projectId: number,
    signal?: AbortSignal
): Promise<ProjectDetail> {
    const response = await fetch(
        `${API_BASE_URL}/projects/${projectId}`,
        { signal }
    );

    if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
    }

    return await response.json();
}
import type { ProjectSummary } from "../types/project";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export async function getProjects(): Promise<ProjectSummary[]> {
    const response = await fetch(`${API_BASE_URL}/projects`);

    if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
    }

    return await response.json();
}
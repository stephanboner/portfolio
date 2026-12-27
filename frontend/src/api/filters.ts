import type { CollectionResponse, FilterKey } from "../types/project";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;


export async function getTags(signal?: AbortSignal): Promise<string[]> {
    return await getFilterOption("tags", signal);
}

export async function getTechnologies(signal?: AbortSignal): Promise<string[]> {
    return await getFilterOption("technologies", signal);
}

export async function getSkills(signal?: AbortSignal): Promise<string[]> {
    return await getFilterOption("skills", signal);
}

async function getFilterOption(type: FilterKey, signal?: AbortSignal): Promise<string[]> {
    const response = await fetch(`${API_BASE_URL}/${type}`, { signal });
    if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
    }
    return await response.json();
}

export async function getCollections(signal?: AbortSignal): Promise<CollectionResponse[]> {
    const response = await fetch(`${API_BASE_URL}/collections`, { signal });
    if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
    }
    return response.json();
}

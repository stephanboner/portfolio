/* Data Objects - also available on the backend */

export interface ProjectSummary {
    id: number;
    name: string;
    short_description: string | null;
    description: string;
    start_date: string;
    end_date: string | null;
    organisation: string | null;
    role: string | null;
    tags: string[];
    technologies: string[];
    skills: string[];
    cover_image: ImageResponse | null;
}

export interface ImageResponse {
    blob_path: string;
    title: string | null;
    alt_text: string | null;
    position: number;
}

export interface LinkResponse {
    url: string;
    description: string;
}

export interface ProjectDetail extends ProjectSummary {
    images: ImageResponse[];
    links: LinkResponse[];
}

/* Search Filters */
export interface ProjectFilters {
    collection?: string;
    search?: string;
    tags?: string[];
    technologies?: string[];
    skills?: string[];
}

export type FilterKey = "tags" | "technologies" | "skills";

export interface CollectionResponse {
    slug: string;
    name: string;
    is_default: boolean;
}

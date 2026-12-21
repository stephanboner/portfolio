export interface ProjectSummary {
    id: number;
    name: string;
    description: string;
    start_date: Date;
    end_date: Date | null;
    organisation: string | null;
    tags: string[];
    technologies: string[];
    skills: string[];
    coverImage: CoverImage | null;
}

export interface CoverImage {
    blob_path: string;
    title: string | null;
    alt_text: string | null;
}

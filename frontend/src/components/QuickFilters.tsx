import type { CollectionResponse } from "../types/project";
import styles from "./ProjectOverview.module.css";

interface QuickFiltersProps {
    collections: readonly CollectionResponse[];
    activeSlug: string | null;
    onSelect: (slug: string | null) => void;
}

export default function QuickFilters({ collections, activeSlug, onSelect }: QuickFiltersProps) {
    return (
        <div className={styles.quick} role="group" aria-label="Project collections">
            <button type="button" aria-pressed={activeSlug === null} onClick={() => onSelect(null)}>
                All projects
            </button>
            {collections.map(({ slug, name }) => (
                <button key={slug} type="button" aria-pressed={activeSlug === slug}
                    onClick={() => onSelect(slug)}>
                    {name}
                </button>
            ))}
        </div>
    );
}

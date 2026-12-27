import { useState, useEffect } from "react";
import { useSearchParams } from "react-router";
import { getProjects } from "../api/projects";
import { getSkills, getTags, getTechnologies, getCollections } from "../api/filters";
import type { ProjectSummary, FilterKey, CollectionResponse } from "../types/project";
import ProjectList from "./ProjectList";
import SearchBar from "./SearchBar";
import FilterGroup from "./FilterGroup";
import QuickFilters from "./QuickFilters";
import styles from "./ProjectOverview.module.css";

const filterGroups = [
    { key: "tags", title: "Tags" },
    { key: "technologies", title: "Technologies" },
    { key: "skills", title: "Skills" },
] as const;

type ProjectResults = {
    query: string;
    projects: ProjectSummary[];
    error?: string;
};

export default function ProjectOverview() {
    const [searchParams, setSearchParams] = useSearchParams();
    const [collections, setCollections] = useState<CollectionResponse[] | null>(null);
    const [collectionError, setCollectionError] = useState(false);
    const [availableFilters, setAvailableFilters] = useState<Record<FilterKey, string[]> | null>(null);
    const [filterError, setFilterError] = useState(false);
    const [open, setOpen] = useState(false);
    const [projectResults, setProjectResults] = useState<ProjectResults | null>(null);

    const search = searchParams.get("search") ?? "";
    const activeFilterCount = filterGroups.reduce((count, { key }) => count + searchParams.getAll(key).length, 0);
    const hasManualFilters = activeFilterCount > 0 || search.length > 0;
    const requestedCollectionSlug = searchParams.get("collection");
    // Use the default collection when no filters are specified.
    const activeCollection =
        requestedCollectionSlug === null && !hasManualFilters
            ? collections?.find(collection => collection.is_default)
            : collections?.find(collection =>
                collection.slug === requestedCollectionSlug &&
                requestedCollectionSlug !== "all"
            );
    const activeCollectionSlug = activeCollection?.slug ?? null;
    const collectionsLoaded = collections !== null;
    const currentQuery = searchParams.toString();
    const currentResults = projectResults?.query === currentQuery ? projectResults : null;

    useEffect(() => {
        const controller = new AbortController();
        const { signal } = controller;
        getCollections(controller.signal).then(data => {
            if (!signal.aborted) setCollections(data);
        }).catch(() => {
            if (signal.aborted) return;
            setCollectionError(true);
            setCollections([]);
        });
        Promise.all([getTags(signal), getTechnologies(signal), getSkills(signal)])
            .then(([tags, technologies, skills]) => {
                if (!signal.aborted) setAvailableFilters({ tags, technologies, skills });
            })
            .catch(() => {
                if (!signal.aborted) setFilterError(true);
            });
        return () => controller.abort();
    }, []);

    useEffect(() => {
        if (!collectionsLoaded) return;
        const controller = new AbortController();
        const { signal } = controller;
        const timer = setTimeout(async () => {
            const filters = new URLSearchParams(currentQuery);
            try {
                const projects = await getProjects({
                    collection: activeCollectionSlug ?? undefined,
                    search: search.trim(),
                    tags: filters.getAll("tags"),
                    technologies: filters.getAll("technologies"),
                    skills: filters.getAll("skills"),
                }, signal);
                if (!signal.aborted) setProjectResults({ query: currentQuery, projects });
            } catch {
                if (!signal.aborted) {
                    setProjectResults({ query: currentQuery, projects: [], error: "Could not load projects." });
                }
            }
        }, search ? 300 : 0);
        return () => {
            clearTimeout(timer);
            controller.abort();
        };
    }, [collectionsLoaded, currentQuery, search, activeCollectionSlug]);

    function selectCollection(value: string | null) {
        setSearchParams({ collection: value ?? "all" });
    }

    function manualParams() {
        const next = new URLSearchParams(searchParams);
        // Make the implicit default explicit before adding a search or checkbox.
        next.set("collection", activeCollectionSlug ?? "all");
        return next;
    }

    function handleSearchChange(value: string) {
        const next = manualParams();
        if (value) next.set("search", value);
        else next.delete("search");
        setSearchParams(next, { replace: true });
    }

    function handleFilterChange(key: FilterKey, value: string) {
        const next = manualParams();
        if (next.has(key, value)) next.delete(key, value);
        else next.append(key, value);
        setSearchParams(next);
    }

    return (
        <section id="projects" className={styles.overview}>
            <div className={styles.heading}>
                <h2>Projects {currentResults && !currentResults.error && <span>({currentResults.projects.length})</span>}</h2>
                {collectionsLoaded && (
                    <div className={styles.controls}>
                        <div className={styles.search}>
                            <SearchBar value={search} onChange={handleSearchChange} />
                        </div>
                        <button type="button" aria-expanded={open} aria-controls="project-filters"
                            onClick={() => setOpen(!open)}>
                            Filters{activeFilterCount > 0 && ` (${activeFilterCount})`}
                        </button>
                    </div>
                )}
            </div>
            {collectionsLoaded && (
                <QuickFilters
                    collections={collections}
                    activeSlug={activeCollectionSlug}
                    onSelect={selectCollection}
                ></QuickFilters>

            )}
            {collectionError && <p role="alert">Collections unavailable. Showing all projects matching your filters.</p>}
            {collectionsLoaded &&
                !collectionError &&
                requestedCollectionSlug !== null &&
                requestedCollectionSlug !== "all" &&
                !activeCollection && (
                    <p role="status">Collection unavailable. Showing all projects matching your filters.</p>

                )}
            <div id="project-filters" hidden={!open}>
                <div className={styles.panel}>
                    {filterError && <p role="alert">Could not load filter options.</p>}
                    {!availableFilters && !filterError && <p>Loading filter options…</p>}
                    {availableFilters && filterGroups.map(({ key, title }) => (
                        <FilterGroup key={key} title={title} options={availableFilters[key]}
                            selected={searchParams.getAll(key)} onToggle={value => handleFilterChange(key, value)} />
                    ))}
                </div>
            </div>
            {collectionsLoaded && hasManualFilters && (
                <div className={styles.selected}>
                    {filterGroups.map(({ key, title }) => [...new Set(searchParams.getAll(key))].map(value => (
                        <button key={key + ":" + value} type="button" onClick={() => handleFilterChange(key, value)}
                            aria-label={`Remove ${title} filter ${value}`}>{value} ×</button>
                    )))}
                    <button type="button" onClick={() => selectCollection(activeCollectionSlug)}>Clear filters</button>
                </div>
            )}
            {currentResults === null ? (
                <p role="status">Loading projects…</p>
            ) : currentResults.error ? (
                <p role="alert">{currentResults.error}</p>
            ) : currentResults.projects.length === 0 ? (
                <p role="status">No matching projects.</p>
            ) : (<ProjectList projects={currentResults.projects} />

            )}
        </section>
    );
}
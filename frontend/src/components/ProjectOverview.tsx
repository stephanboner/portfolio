import { useState, useEffect } from "react";
import { useSearchParams } from "react-router";

import { getProjects } from "../api/projects";
import { getTags, getTechnologies, getSkills } from "../api/filters";
import type { ProjectSummary, FilterKey } from "../types/project";
import ProjectGrid from "./ProjectGrid";
import SearchBar from "./SearchBar";
import FilterGroup from "./FilterGroup";

export default function ProjectOverview() {
    const [searchParams, setSearchParams] = useSearchParams();
    const search = searchParams.get("search") ?? "";
    const hasActiveFilters = searchParams.size > 0

    const [availableTags, setAvailableTags] = useState<string[]>([]);
    const [availableTechnologies, setAvailableTechnologies] = useState<string[]>([]);
    const [availableSkills, setAvailableSkills] = useState<string[]>([]);
    const [projects, setProjects] = useState<ProjectSummary[]>([]);

    const [filterError, setFilterError] = useState<string | null>(null);
    const [projectError, setProjectError] = useState<string | null>(null);

    useEffect(() => {
        const controller = new AbortController();
        const timer = setTimeout(() => {
            getProjects({
                search,
                tags: searchParams.getAll("tags"),
                technologies: searchParams.getAll("technologies"),
                skills: searchParams.getAll("skills")
            }, controller.signal)
                .then(data => { //additional check if fetch run successfully but got aborted later, e.g. while processing the answer
                    if (!controller.signal.aborted) {
                        setProjectError(null);
                        setProjects(data);
                    }
                })
                .catch(error => {
                    if (!controller.signal.aborted) {
                        console.error(error);
                        setProjects([]);
                        setProjectError("Could not load projects.");
                    }
                });
        }, 300); // Debounce for 300ms - wait, if search changes in the meantime, then abort the fetch and start a new one after 300ms
        return () => {
            clearTimeout(timer);
            controller.abort(); // Cleanup on unmount or when search changes
        };
    }, [searchParams, search]);

    useEffect(() => {
        const controller = new AbortController();
        Promise.all([
            getTags(controller.signal),
            getTechnologies(controller.signal),
            getSkills(controller.signal)
        ]).then(([tags, technologies, skills]) => {
            if (!controller.signal.aborted) {
                setAvailableTags(tags);
                setAvailableTechnologies(technologies);
                setAvailableSkills(skills);
            }
        }).catch(error => {
            if (!controller.signal.aborted) {
                console.error(error);
                setFilterError("Could not load filter options.");
            }
        });
        return () => controller.abort();
    }, []);

    function handleSearchChange(value: string) {
        const params = new URLSearchParams(searchParams);
        if (value) {
            params.set("search", value);
        } else {
            params.delete("search");
        }
        setSearchParams(params, { replace: true });
    }

    function handleFilterChange(filterType: FilterKey, value: string) {
        const params = new URLSearchParams(searchParams)
        if (params.has(filterType, value)) {
            params.delete(filterType, value)
        } else {
            params.append(filterType, value)
        }
        setSearchParams(params, { replace: false });
    }

    function handleResetFilters() {
        const params = new URLSearchParams()
        setSearchParams(params);
    }

    return (
        <section id="projects">
            <h2>Projects</h2>
            <SearchBar value={search}
                onChange={handleSearchChange} />
            <button
                onClick={handleResetFilters}
                disabled={!hasActiveFilters}
            >
                Reset all filters
            </button>
            {filterError && <p role="alert">{filterError}</p>}
            <FilterGroup
                title="Tags"
                options={availableTags}
                selected={searchParams.getAll("tags")}
                onToggle={(value) => handleFilterChange("tags", value)} />
            <FilterGroup
                title="Technologies"
                options={availableTechnologies}
                selected={searchParams.getAll("technologies")}
                onToggle={(value) => handleFilterChange("technologies", value)} />
            <FilterGroup
                title="Skills"
                options={availableSkills}
                selected={searchParams.getAll("skills")}
                onToggle={(value) => handleFilterChange("skills", value)} />
            {projectError ? (
                <p role="alert">{projectError}</p>
            ) : (
                <ProjectGrid projects={projects} />
            )}
        </section>
    );
}
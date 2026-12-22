import { useState, useEffect } from "react";
import { useSearchParams } from "react-router";

import { getProjects } from "../api/projects";
import type { ProjectSummary } from "../types/project";
import ProjectGrid from "../components/ProjectGrid";
import SearchBar from "../components/SearchBar";

export default function ProjectOverview() {
    const [searchParams, setSearchParams] = useSearchParams();
    const [projects, setProjects] = useState<ProjectSummary[]>([]);
    const search = searchParams.get("search") ?? "";

    useEffect(() => {
        const controller = new AbortController();
        const timer = setTimeout(() => {
            getProjects({ search: search }, controller.signal)
                .then(data => { //additional check if fetch run successfully but got aborted later, e.g. while processing the answer
                    if (!controller.signal.aborted) {
                        setProjects(data);
                    }
                })
                .catch(error => {
                    if (!controller.signal.aborted) {
                        console.error(error);
                    }
                });
        }, 300); // Debounce for 300ms
        return () => {
            clearTimeout(timer);
            controller.abort(); // Cleanup on unmount or when search changes
        };
    }, [search]);

    function handleSearchChange(value: string) {
        const params = new URLSearchParams(searchParams);
        if (value) {
            params.set("search", value);
        } else {
            params.delete("search");
        }
        setSearchParams(params, { replace: true });
    }

    return (
        <section>
            <SearchBar value={search}
                onChange={handleSearchChange} />
            <ProjectGrid projects={projects} />
        </section>
    );
}
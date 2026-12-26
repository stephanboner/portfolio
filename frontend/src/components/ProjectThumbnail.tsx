import styles from "./ProjectThumbnail.module.css"

import type { ImageResponse } from "../types/project"
import { useState } from "react";
import { getImageUrl } from "../utils/images";

interface ProjectThumbnailProps {
    name: string;
    image: ImageResponse | null;
}

function getInitials(name: string): string {
    const initials = name
        .trim()
        .split(/\s+/)
        .slice(0, 2)
        .map(word => word.charAt(0))
        .join("")
        .toUpperCase();
    return initials || "?";
}

export default function ProjectThumbnail({ name, image }: ProjectThumbnailProps) {
    const [hasError, setHasError] = useState(false);
    return (
        <div className={styles.thumbnail}>
            {image && !hasError ? (
                <img
                    src={getImageUrl(image.blob_path)}
                    alt={image.alt_text ?? ""}
                    loading="lazy"
                    onError={() => setHasError(true)}></img>
            ) : (
                <div>{getInitials(name)}</div>
            )
            }
        </div>
    );
}
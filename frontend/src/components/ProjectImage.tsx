import { useState } from "react";
import type { ImageResponse } from "../types/project";
import { getImageUrl } from "../utils/images";

interface ProjectImageProps {
    image: ImageResponse;
}

export default function ProjectImage({ image }: ProjectImageProps) {
    const [hasError, setHasError] = useState(false);
    if (hasError || !image.blob_path) {
        return <p role="status">Image unavailable</p>;
    }

    const imageUrl = getImageUrl(image.blob_path);
    return (
        <a href={imageUrl} target="_blank" rel="noopener noreferrer"
            aria-label={`Open full image in a new tab – ${image.alt_text || image.title || image.position}`}>
            <img src={imageUrl} alt={image.alt_text ?? image.title ?? ""}
                onError={() => setHasError(true)} />
        </a>
    );
}
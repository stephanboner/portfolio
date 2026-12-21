
import type { ImageResponse } from "../types/project";
import { getImageUrl } from "../utils/images";

interface ProjectImageProps {
    image: ImageResponse;
}

export default function ProjectImage({ image}: ProjectImageProps) {
    return (
        <article>
            <img
                src={getImageUrl(image.blob_path)}
                alt={image.alt_text ?? image.title ?? ""}
                height={300}
            />
        </article>
    );
}

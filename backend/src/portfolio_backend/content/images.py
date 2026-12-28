
import re
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps

MAX_SIZE = 1200
WEBP_QUALITY = 80


@dataclass(frozen=True)
class ProcessedImage:
    blob_path: str
    data: bytes
    width: int
    height: int


def calculate_hash(data: bytes) -> str:
    """Use the final WebP bytes to version the public URL."""
    return sha256(data).hexdigest()[:16]


def convert_image(
    image: Image.Image,
    max_size: int = MAX_SIZE,
    quality: int = WEBP_QUALITY,
) -> bytes:
    """Return a resized WebP, preserving transparency and removing metadata."""
    if max_size < 1 or not 0 <= quality <= 100:
        raise ValueError("Expected a positive max_size and quality between 0 and 100.")
    if getattr(image, "is_animated", False):
        raise ValueError("Animated images are not supported.")

    oriented = ImageOps.exif_transpose(image)
    has_alpha = "A" in oriented.getbands() or "transparency" in oriented.info
    with oriented.convert("RGBA" if has_alpha else "RGB") as resized:
        resized.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        resized.info.clear()
        with BytesIO() as buffer:
            resized.save(buffer, format="WEBP", quality=quality)
            return buffer.getvalue()


def process_image(project_directory: Path, filename: str) -> ProcessedImage:
    """Read a local image. The project directory name must match its slug."""
    slug = project_directory.name
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"Invalid project directory name: {slug!r}")

    # Only allow files directly inside the project directory.
    if not filename or filename in {".", ".."} or "/" in filename or "\\" in filename:
        raise ValueError(f"Expected a plain image filename: {filename!r}")
    path = project_directory / filename
    if project_directory.is_symlink() or path.is_symlink():
        raise ValueError(f"Symbolic links are not allowed: {path}")
    if not path.is_file():
        raise FileNotFoundError(f"Project image not found: {path}")

    try:
        with Image.open(path, formats=("PNG", "JPEG", "WEBP")) as source:
            data = convert_image(source)
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        raise ValueError(f"Cannot process {path}: {error}") from error

    # Read the output dimensions from the WebP header, without decoding pixels.
    with Image.open(BytesIO(data)) as result:
        width, height = result.size

    stem = re.sub(r"[^a-z0-9]+", "-", path.stem.lower()).strip("-") or "image"
    return ProcessedImage(
        blob_path=f"{slug}/{stem}-{calculate_hash(data)}.webp",
        data=data,
        width=width,
        height=height,
    )

"""Image validation and normalization for multimodal providers."""

import io

from PIL import Image, UnidentifiedImageError

from app.core.config import settings


class ImageProcessor:
    """Validate image byte limits and normalize images to JPEG."""

    def normalize(self, payload: bytes) -> bytes:
        """Return a safe RGB JPEG representation of an image payload."""
        if not payload or len(payload) > settings.max_image_size:
            raise ValueError("Image exceeds the configured maximum size.")
        try:
            with Image.open(io.BytesIO(payload)) as image:
                rgb = image.convert("RGB")
                buffer = io.BytesIO()
                rgb.save(buffer, format="JPEG", quality=90, optimize=True)
                return buffer.getvalue()
        except UnidentifiedImageError as exc:
            raise ValueError("Unsupported or invalid image file.") from exc

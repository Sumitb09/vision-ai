"""Image decoding helpers."""

import base64
import binascii

import cv2
import numpy as np


class InvalidImageError(ValueError):
    """Raised when a supplied image cannot be decoded."""


def base64_to_image(image_string: str) -> np.ndarray:
    """Decode a data URL or a raw base64-encoded image into an OpenCV image."""
    payload = image_string.split(",", maxsplit=1)[-1].strip()
    try:
        image_bytes = base64.b64decode(payload, validate=True)
    except (ValueError, binascii.Error) as exc:
        raise InvalidImageError("Image must be valid base64 data.") from exc
    image = cv2.imdecode(np.frombuffer(image_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise InvalidImageError("Image data is not a supported image format.")
    return image

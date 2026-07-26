"""Document rasterization and multimodal document analysis."""

import io

from PIL import Image, ImageDraw

from app.core.config import settings
from app.services.multimodal.image_processor import ImageProcessor


class DocumentProcessor:
    """Extract representative images and native text from supported document formats."""

    def __init__(self, image_processor: ImageProcessor | None = None) -> None:
        self._image_processor = image_processor or ImageProcessor()

    def extract(self, payload: bytes, filename: str) -> tuple[list[bytes], str]:
        """Return JPEG page previews and native text for a PDF, DOCX, PPTX, or image."""
        if len(payload) > settings.max_document_size:
            raise ValueError("Document exceeds the configured maximum size.")
        suffix = filename.rsplit(".", maxsplit=1)[-1].lower() if "." in filename else ""
        if suffix in {"png", "jpg", "jpeg", "webp"}:
            return [self._image_processor.normalize(payload)], ""
        if suffix == "pdf":
            try:
                import fitz
            except ImportError as exc:
                raise RuntimeError("PyMuPDF is required for PDF analysis.") from exc
            document = fitz.open(stream=payload, filetype="pdf")
            pages, text = [], []
            for page in document:
                text.append(page.get_text())
                pixmap = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
                pages.append(self._image_processor.normalize(pixmap.tobytes("png")))
            return pages, "\n".join(text)
        if suffix == "docx":
            try:
                from docx import Document
            except ImportError as exc:
                raise RuntimeError(
                    "python-docx is required for DOCX analysis."
                ) from exc
            document = Document(io.BytesIO(payload))
            return [], "\n".join(paragraph.text for paragraph in document.paragraphs)
        if suffix == "pptx":
            try:
                from pptx import Presentation
            except ImportError as exc:
                raise RuntimeError(
                    "python-pptx is required for PPTX analysis."
                ) from exc
            presentation = Presentation(io.BytesIO(payload))
            text = [
                shape.text
                for slide in presentation.slides
                for shape in slide.shapes
                if hasattr(shape, "text")
            ]
            return [], "\n".join(text)
        raise ValueError(
            "Supported document formats are PDF, DOCX, PPTX, PNG, and JPEG."
        )

    def render_text_preview(self, text: str) -> bytes:
        """Render extracted native text into a JPEG preview for vision providers."""
        image = Image.new("RGB", (1400, 1800), "white")
        draw = ImageDraw.Draw(image)
        y = 30
        for line in text[:12000].splitlines() or ["No extractable text found."]:
            draw.text((30, y), line[:180], fill="black")
            y += 24
            if y > 1760:
                break
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=90)
        return buffer.getvalue()

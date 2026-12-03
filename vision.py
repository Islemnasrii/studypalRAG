import base64
import io
from typing import Any

from langchain_core.messages import HumanMessage
from PIL import Image

MAX_IMAGE_DIMENSION = 1280


def encode_image_to_data_url(image_bytes: bytes, mime_type: str = "image/png") -> str:
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{b64}"


def _downscale_image_bytes(image_bytes: bytes, max_dimension: int = MAX_IMAGE_DIMENSION) -> tuple[bytes, str]:
    
    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            fmt = (img.format or "PNG").upper()
            if max(img.size) > max_dimension:
                ratio = max_dimension / max(img.size)
                new_size = (max(1, int(img.width * ratio)), max(1, int(img.height * ratio)))
                img = img.resize(new_size, Image.LANCZOS)

            if fmt in ("JPEG", "JPG") and img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            buf = io.BytesIO()
            img.save(buf, format=fmt)
            mime = f"image/{'jpeg' if fmt == 'JPEG' else fmt.lower()}"
            return buf.getvalue(), mime
    except Exception:
        return image_bytes, "image/png"


def uploaded_file_to_data_url(uploaded_file) -> str:

    resized_bytes, mime = _downscale_image_bytes(uploaded_file.getvalue())
    return encode_image_to_data_url(resized_bytes, mime)


# ... (keep the top part of vision.py the same) ...

VISION_DESCRIBE_PROMPT = """
You are an AI tutor assisting a student with their revision. 
Analyze the attached image and describe its academic or educational content in detail.

RULES:
1. If it contains text, equations, or formulas, transcribe the key parts accurately.
2. If it contains a graph, diagram, chart, or table, explain the labels, axes, trends, and what it represents.
3. If it is a photo of handwritten notes or a textbook page, summarize the core concepts.
4. Do NOT give advice on how to solve it yet—just objectively describe what is there so the text model can understand it.
5. Be factual and concise (2-5 sentences). 
""".strip()


def describe_image(vision_model, text: str, uploaded_files: list) -> str:
    """Call the vision model exactly once to turn the attached image(s)
    into a plain-text description."""
    # We pass the text prompt (which might be empty) and the images
    message = build_multimodal_message(
        text or "Describe the educational content of this image.", uploaded_files
    )
    result = vision_model.invoke(
        [{"role": "system", "content": VISION_DESCRIBE_PROMPT}, message]
    )
    return (result.content or "").strip()


def build_multimodal_message(text: str, uploaded_files: list) -> HumanMessage:

    content: list[dict[str, Any]] = []

    if text:
        content.append({"type": "text", "text": text})

    for uploaded_file in uploaded_files:
        content.append(
            {
                "type": "image_url",
                "image_url": {"url": uploaded_file_to_data_url(uploaded_file)},
            }
        )

    return HumanMessage(content=content)


def sanitize_stored_message(message: dict) -> dict:
    
    content = message.get("content") or ""
    images = message.get("images")
    if images:
        note = f"[User attached {len(images)} screenshot(s) earlier — already reviewed in this conversation]"
        content = f"{content}\n{note}" if content else note
    return {"role": message["role"], "content": content}
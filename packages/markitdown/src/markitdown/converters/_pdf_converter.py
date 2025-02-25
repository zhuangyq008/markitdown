import fitz  # PyMuPDF
import logging
import pdfminer
import pdfminer.high_level
import os
from typing import Union
from pathlib import Path
from ._base import DocumentConverter, DocumentConverterResult
from ._image_converter import ImageConverter

logger = logging.getLogger(__name__)


class PdfConverter(DocumentConverter):
    """
    Converts PDFs to Markdown. Most style information is ignored, so the results are essentially plain-text.
    """

    def __init__(
        self, priority: float = DocumentConverter.PRIORITY_SPECIFIC_FILE_FORMAT
    ):
        super().__init__(priority=priority)

    def convert(self, local_path, **kwargs) -> Union[None, DocumentConverterResult]:
        # Bail if not a PDF
        extension = kwargs.get("file_extension", "")
        if extension.lower() != ".pdf":
            return None

        logger.info(f"Starting PDF conversion for: {local_path}")
        
        # Extract text content
        text_content = pdfminer.high_level.extract_text(local_path)
        
        # Extract and process images
        image_dir = Path(kwargs.get("output_dir", ".")) / "images"
        image_dir.mkdir(exist_ok=True)
        
        doc = fitz.open(local_path)
        image_refs = []
        
        for page_num, page in enumerate(doc):
            image_list = page.get_images(full=True)
            for img_index, img in enumerate(image_list):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                
                # Save and process image
                logger.info(f"Processing image {img_index+1} from page {page_num+1}")
                image_path = image_dir / f"page{page_num+1}_img{img_index+1}.{base_image['ext']}"
                with open(image_path, "wb") as f:
                    f.write(image_bytes)
                
                # Generate markdown image reference with error handling
                try:
                    image_converter = ImageConverter()
                    result = image_converter.convert(
                        image_path, 
                        output_dir=image_dir,
                        file_extension=image_path.suffix
                    )
                    processed_text = result.text_content
                    
                    # Extract description if present
                    description = ""
                    if "# Description:" in processed_text:
                        description = processed_text.split("# Description:")[1].strip()
                    
                    # Add image reference with description
                    image_ref = f"![Page {page_num+1} Image {img_index+1}]({image_path.name})"
                    if description:
                        image_ref += f"\n\n{description}\n"
                    image_refs.append(image_ref)
                except Exception as e:
                    logger.error(f"Error processing image {image_path}: {str(e)}", exc_info=True)

        # Combine text and image references
        logger.info(f"Completed PDF conversion with {len(image_refs)} images processed")
        full_content = text_content + "\n\n" + "\n".join(image_refs)
        
        return DocumentConverterResult(
            title=None,
            text_content=full_content,
        )

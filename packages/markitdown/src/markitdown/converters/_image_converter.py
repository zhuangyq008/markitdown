import base64
import json
import logging
import mimetypes
import boto3
from pathlib import Path
from typing import Union
from ._base import DocumentConverter, DocumentConverterResult
from ._media_converter import MediaConverter

logger = logging.getLogger(__name__)


class ImageConverter(MediaConverter):
    """
    Converts images to markdown via extraction of metadata (if `exiftool` is installed), OCR (if `easyocr` is installed), 
    and description via AWS Bedrock's nova-lite-v1 model for image analysis.
    Uses default AWS credentials and region configuration.
    """

    def __init__(
        self, priority: float = DocumentConverter.PRIORITY_SPECIFIC_FILE_FORMAT
    ):
        super().__init__(priority=priority)
        self._bedrock_client = None

    def _init_bedrock_client(self):
        if self._bedrock_client is None:
            self._bedrock_client = boto3.client('bedrock-runtime')
        return self._bedrock_client

    def convert(self, local_path, **kwargs) -> Union[None, DocumentConverterResult]:
        extension = kwargs.get("file_extension", "")
        logger.info(f"Starting image conversion for: {local_path}")
        
        # Bail if not an image
        if extension.lower() not in [".jpg", ".jpeg", ".png"]:
            logger.warning(f"Skipping unsupported file format: {extension}")
            return None

        md_content = ""

        # Add metadata
        logger.info("Extracting image metadata")
        metadata = self._get_metadata(local_path, kwargs.get("exiftool_path"))

        if metadata:
            for f in [
                "ImageSize",
                "Title",
                "Caption",
                "Description",
                "Keywords",
                "Artist",
                "Author",
                "DateTimeOriginal",
                "CreateDate",
                "GPSPosition",
            ]:
                if f in metadata:
                    md_content += f"{f}: {metadata[f]}\n"

        # Try describing the image with AWS Bedrock
        logger.info("Generating image description using AWS Bedrock")
        try:
            description = self._get_llm_description(
                local_path,
                extension,
                prompt=kwargs.get("llm_prompt"),
            )
            if description:
                md_content += "\n# Description:\n" + description.strip() + "\n"
        except Exception as e:
            logger.error(f"Error getting image description from Bedrock: {str(e)}", exc_info=True)

        return DocumentConverterResult(
            title=None,
            text_content=md_content,
        )

    def _get_llm_description(self, local_path, extension, prompt=None):
        if prompt is None or prompt.strip() == "":
            prompt = "Write a detailed caption for this image."

        # Read and encode image
        with open(local_path, "rb") as image_file:
            binary_data = image_file.read()
            base64_string = base64.b64encode(binary_data).decode("utf-8")
            
            # Determine format based on file extension
            image_format = extension.lower().lstrip('.')
            if image_format in ['jpg', 'jpeg']:
                image_format = 'jpeg'

        # Define system prompt
        system_list = [
            {
                "text": "You are an expert at analyzing and describing images in detail."
            }
        ]

        # Define user message with image and prompt
        message_list = [
            {
                "role": "user",
                "content": [
                    {
                        "image": {
                            "format": image_format,
                            "source": {"bytes": base64_string},
                        }
                    },
                    {
                        "text": prompt
                    }
                ],
            }
        ]

        # Configure inference parameters
        inference_config = {
            "maxTokens": 1000,
            "topP": 0.1,
            "topK": 20,
            "temperature": 0.3
        }

        # Prepare request body
        request_body = {
            "schemaVersion": "messages-v1",
            "messages": message_list,
            "system": system_list,
            "inferenceConfig": inference_config,
        }

        try:
            bedrock_client = self._init_bedrock_client()
            response = bedrock_client.invoke_model(
                modelId='us.amazon.nova-lite-v1:0',
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            description = response_body["output"]["message"]["content"][0]["text"]
            logger.info("Successfully generated image description")
            return description
        except Exception as e:
            logger.error(f"Error calling Bedrock: {str(e)}", exc_info=True)
            return None

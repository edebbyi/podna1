"""
Ingestion Agent - Process uploaded ZIP files
Extracts images, creates embeddings, generates captions
"""

import zipfile
import io
import os
from pathlib import Path
from typing import List, Tuple
from uuid import UUID
from PIL import Image
import numpy as np
from loguru import logger

from core.config import settings
from services.storage import StorageService
from services.embeddings import EmbeddingService
from services.vision import VisionService

class IngestionAgent:
    """
    Agent responsible for ingesting portfolio images
    Steps:
    1. Unzip upload
    2. Deduplicate images
    3. Normalize filenames
    4. Generate embeddings (CLIP)
    5. Generate captions (Gemini 2.5 Flash)
    6. Store metadata
    """
    
    def __init__(self):
        self.storage = StorageService()
        self.embeddings = EmbeddingService()
        self.vision = VisionService()
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.webp'}
    
    async def process_upload(
        self,
        zip_content: bytes,
        user_id: UUID,
        portfolio_id: UUID
    ) -> Tuple[int, List[dict]]:
        """
        Process ZIP upload and return processed images
        
        Returns:
            Tuple of (image_count, image_metadata_list)
        """
        logger.info(f"Starting ingestion for portfolio {portfolio_id}")
        
        # Extract images from ZIP
        images = self._extract_images(zip_content)
        
        if len(images) < settings.MIN_PORTFOLIO_IMAGES:
            raise ValueError(
                f"Portfolio must contain at least {settings.MIN_PORTFOLIO_IMAGES} images. "
                f"Found {len(images)}."
            )
        
        # Deduplicate
        images = self._deduplicate_images(images)
        logger.info(f"Processing {len(images)} unique images")
        
        # Process each image
        processed_images = []
        for idx, (filename, image_data) in enumerate(images):
            try:
                metadata = await self._process_single_image(
                    image_data=image_data,
                    filename=filename,
                    user_id=user_id,
                    portfolio_id=portfolio_id,
                    index=idx
                )
                processed_images.append(metadata)
                
                if (idx + 1) % 10 == 0:
                    logger.info(f"Processed {idx + 1}/{len(images)} images")
                    
            except Exception as e:
                logger.error(f"Failed to process {filename}: {e}")
                continue
        
        logger.info(f"Successfully processed {len(processed_images)} images")
        return len(processed_images), processed_images
    
    def _extract_images(self, zip_content: bytes) -> List[Tuple[str, bytes]]:
        """Extract image files from ZIP"""
        images = []
        
        with zipfile.ZipFile(io.BytesIO(zip_content)) as zf:
            for file_info in zf.filelist:
                # Skip directories and hidden files
                if file_info.is_dir() or file_info.filename.startswith('.'):
                    continue
                
                # Check file extension
                ext = Path(file_info.filename).suffix.lower()
                if ext not in self.supported_formats:
                    continue
                
                # Read image data
                with zf.open(file_info) as f:
                    image_data = f.read()
                    images.append((file_info.filename, image_data))
        
        return images
    
    def _deduplicate_images(
        self,
        images: List[Tuple[str, bytes]]
    ) -> List[Tuple[str, bytes]]:
        """Remove duplicate images based on content hash"""
        seen_hashes = set()
        unique_images = []
        
        for filename, image_data in images:
            # Simple hash-based deduplication
            content_hash = hash(image_data)
            
            if content_hash not in seen_hashes:
                seen_hashes.add(content_hash)
                unique_images.append((filename, image_data))
        
        removed = len(images) - len(unique_images)
        if removed > 0:
            logger.info(f"Removed {removed} duplicate images")
        
        return unique_images
    
    async def _process_single_image(
        self,
        image_data: bytes,
        filename: str,
        user_id: UUID,
        portfolio_id: UUID,
        index: int
    ) -> dict:
        """Process a single image: upload, embed, caption"""
        
        # Load image
        image = Image.open(io.BytesIO(image_data))
        width, height = image.size
        
        # Generate normalized filename
        ext = Path(filename).suffix
        normalized_name = f"portfolio_{portfolio_id}_{index:04d}{ext}"
        
        # Upload original
        url_original = await self.storage.upload_image(
            image_data=image_data,
            filename=normalized_name,
            user_id=user_id
        )
        
        # Create and upload preview (512px max dimension)
        preview_data = self._create_preview(image)
        preview_name = f"preview_{normalized_name}"
        url_preview = await self.storage.upload_image(
            image_data=preview_data,
            filename=preview_name,
            user_id=user_id
        )
        
        # Generate embedding
        embedding = await self.embeddings.generate_embedding(image)
        
        # Generate caption (optional, for reference)
        caption = await self.vision.generate_caption(image_data)
        
        return {
            'filename': normalized_name,
            'url_original': url_original,
            'url_preview': url_preview,
            'width': width,
            'height': height,
            'embedding': embedding.tolist(),
            'caption': caption
        }
    
    def _create_preview(self, image: Image.Image, max_size: int = 512) -> bytes:
        """Create a preview/thumbnail of the image"""
        # Calculate new size maintaining aspect ratio
        image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        
        # Convert to RGB if necessary
        if image.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            background.paste(image, mask=image.split()[-1])
            image = background
        
        # Save to bytes
        buffer = io.BytesIO()
        image.save(buffer, format='JPEG', quality=85, optimize=True)
        return buffer.getvalue()

"""
Image Generation Agent - Handles AI image generation with Imagen-4 Ultra
"""
from typing import Dict, List, Optional
from uuid import UUID, uuid4
from datetime import datetime
from backend.services.replicate_service import get_replicate_service
from backend.services.storage_service import get_storage_service
import requests
from io import BytesIO

class GenerationAgent:
    def __init__(self, replicate_api_token: str, supabase_url: str, supabase_key: str):
        self.replicate = get_replicate_service(replicate_api_token)
        self.storage = get_storage_service(supabase_url, supabase_key)
    
    async def generate_images(
        self,
        user_id: str,
        prompt: str,
        num_images: int = 4,
        aspect_ratio: str = "1:1",
        output_format: str = "webp",
        output_quality: int = 85,
        style_modifiers: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Generate images using Imagen-4 Ultra
        
        Args:
            user_id: User ID
            prompt: Base prompt for generation
            num_images: Number of images to generate (1-4)
            aspect_ratio: Image aspect ratio
            output_format: Image format
            output_quality: Quality setting
            style_modifiers: Additional style modifiers
            
        Returns:
            List of generation results with URLs and metadata
        """
        try:
            # Enhance prompt with style modifiers
            enhanced_prompt = prompt
            if style_modifiers:
                style_text = ", ".join(style_modifiers)
                enhanced_prompt = f"{prompt}, {style_text}"
            
            # Add fashion-specific quality boosters
            enhanced_prompt = f"{enhanced_prompt}, high fashion photography, professional lighting, sharp focus, haute couture quality"
            
            # Generate images
            image_urls = await self.replicate.generate_image(
                prompt=enhanced_prompt,
                aspect_ratio=aspect_ratio,
                output_format=output_format,
                output_quality=output_quality,
                num_outputs=num_images,
                safety_tolerance=2
            )
            
            results = []
            
            # Process each generated image
            for idx, image_url in enumerate(image_urls):
                try:
                    # Download image
                    response = requests.get(image_url)
                    response.raise_for_status()
                    image_data = response.content
                    
                    # Upload to Supabase
                    filename = f"generation_{uuid4()}.{output_format}"
                    storage_url = await self.storage.upload_image(
                        image_data=image_data,
                        filename=filename,
                        user_id=user_id,
                        folder="generations"
                    )
                    
                    result = {
                        "id": str(uuid4()),
                        "url": storage_url,
                        "prompt": enhanced_prompt,
                        "original_prompt": prompt,
                        "style_modifiers": style_modifiers or [],
                        "aspect_ratio": aspect_ratio,
                        "format": output_format,
                        "quality": output_quality,
                        "created_at": datetime.utcnow().isoformat(),
                        "index": idx
                    }
                    
                    results.append(result)
                    
                except Exception as e:
                    print(f"Error processing generated image {idx}: {e}")
                    continue
            
            return results
            
        except Exception as e:
            print(f"Error in image generation: {e}")
            raise
    
    async def generate_targeted(
        self,
        user_id: str,
        constraints: Dict,
        style_profile: Dict,
        num_images: int = 4
    ) -> List[Dict]:
        """
        Generate images with specific constraints based on user's style profile
        
        Args:
            user_id: User ID
            constraints: User-specified constraints (garment_type, colors, etc.)
            style_profile: User's style profile data
            num_images: Number of images to generate
            
        Returns:
            List of generation results
        """
        # Build targeted prompt
        prompt_parts = []
        
        # Garment type
        if garment_type := constraints.get("garment_type"):
            prompt_parts.append(garment_type)
        
        # Colors
        if colors := constraints.get("colors"):
            color_text = " and ".join(colors)
            prompt_parts.append(f"in {color_text} colors")
        
        # Fabric
        if fabric := constraints.get("fabric"):
            prompt_parts.append(f"made of {fabric}")
        
        # Style from profile
        if top_styles := style_profile.get("top_style_labels", []):
            style_text = ", ".join([s["label"] for s in top_styles[:3]])
            prompt_parts.append(f"{style_text} style")
        
        # Occasion
        if occasion := constraints.get("occasion"):
            prompt_parts.append(f"for {occasion} occasion")
        
        # Additional details
        if details := constraints.get("details"):
            prompt_parts.append(details)
        
        # Combine into prompt
        prompt = ", ".join(prompt_parts)
        
        # Add fashion context
        prompt = f"Fashion design: {prompt}"
        
        return await self.generate_images(
            user_id=user_id,
            prompt=prompt,
            num_images=num_images,
            style_modifiers=style_profile.get("aesthetic_keywords", [])[:5]
        )
    
    async def generate_exploratory(
        self,
        user_id: str,
        style_profile: Dict,
        num_images: int = 4,
        creativity: float = 0.7
    ) -> List[Dict]:
        """
        Generate exploratory images based on learned style with creative variation
        
        Args:
            user_id: User ID
            style_profile: User's style profile
            num_images: Number of images
            creativity: Creativity level (0-1)
            
        Returns:
            List of generation results
        """
        # Extract style elements
        top_styles = style_profile.get("top_style_labels", [])[:3]
        aesthetic_keywords = style_profile.get("aesthetic_keywords", [])[:5]
        common_garments = style_profile.get("common_garments", [])[:3]
        color_palette = style_profile.get("color_palette", [])[:5]
        
        # Build exploratory prompt
        prompt_parts = []
        
        if common_garments:
            garment = common_garments[0]  # Most common
            prompt_parts.append(f"Fashion design featuring {garment}")
        else:
            prompt_parts.append("Fashion design")
        
        if top_styles:
            style_text = ", ".join([s["label"] for s in top_styles])
            prompt_parts.append(f"{style_text} aesthetic")
        
        if color_palette:
            colors = ", ".join(color_palette[:3])
            prompt_parts.append(f"color palette: {colors}")
        
        # Add creative elements based on creativity level
        if creativity > 0.5:
            prompt_parts.append("innovative design, unique details")
        
        prompt = ", ".join(prompt_parts)
        
        return await self.generate_images(
            user_id=user_id,
            prompt=prompt,
            num_images=num_images,
            style_modifiers=aesthetic_keywords
        )
    
    async def regenerate_with_feedback(
        self,
        user_id: str,
        original_prompt: str,
        feedback: str,
        style_modifiers: List[str],
        num_images: int = 2
    ) -> List[Dict]:
        """
        Regenerate images incorporating user feedback
        
        Args:
            user_id: User ID
            original_prompt: Original prompt
            feedback: User's text feedback
            style_modifiers: Style modifiers from original
            num_images: Number of new images
            
        Returns:
            List of generation results
        """
        # Combine original prompt with feedback
        enhanced_prompt = f"{original_prompt}. User feedback: {feedback}"
        
        return await self.generate_images(
            user_id=user_id,
            prompt=enhanced_prompt,
            num_images=num_images,
            style_modifiers=style_modifiers
        )
    
    async def batch_generate(
        self,
        user_id: str,
        prompts: List[str],
        style_modifiers: Optional[List[str]] = None
    ) -> List[List[Dict]]:
        """
        Generate multiple batches of images from different prompts
        
        Args:
            user_id: User ID
            prompts: List of prompts
            style_modifiers: Style modifiers to apply to all
            
        Returns:
            List of generation result lists
        """
        all_results = []
        
        for prompt in prompts:
            try:
                results = await self.generate_images(
                    user_id=user_id,
                    prompt=prompt,
                    num_images=1,
                    style_modifiers=style_modifiers
                )
                all_results.append(results)
            except Exception as e:
                print(f"Error generating batch for prompt '{prompt}': {e}")
                all_results.append([])
        
        return all_results

def create_generation_agent(
    replicate_api_token: str,
    supabase_url: str,
    supabase_key: str
) -> GenerationAgent:
    """Factory function to create GenerationAgent"""
    return GenerationAgent(replicate_api_token, supabase_url, supabase_key)

import replicate
import os
from typing import List, Optional
import base64
from io import BytesIO
from PIL import Image

class ReplicateService:
    def __init__(self, api_token: str):
        self.client = replicate.Client(api_token=api_token)
        
    async def generate_image(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        output_format: str = "webp",
        output_quality: int = 80,
        num_outputs: int = 1,
        safety_tolerance: int = 2
    ) -> List[str]:
        """
        Generate images using Imagen-4 Ultra via Replicate
        
        Args:
            prompt: Text prompt for image generation
            aspect_ratio: Image aspect ratio (1:1, 16:9, 9:16, 4:3, 3:4)
            output_format: Image format (webp, jpg, png)
            output_quality: Quality 0-100
            num_outputs: Number of images to generate (1-4)
            safety_tolerance: Safety filter tolerance 1-6
            
        Returns:
            List of image URLs
        """
        try:
            output = self.client.run(
                "blackforestlabs/flux-1.1-pro-ultra",
                input={
                    "prompt": prompt,
                    "aspect_ratio": aspect_ratio,
                    "output_format": output_format,
                    "output_quality": output_quality,
                    "num_outputs": num_outputs,
                    "safety_tolerance": safety_tolerance,
                }
            )
            
            # Handle different output types
            if isinstance(output, list):
                return output
            elif hasattr(output, 'url'):
                return [output.url]
            else:
                return [str(output)]
                
        except Exception as e:
            print(f"Error generating image: {e}")
            raise
    
    async def generate_caption(self, image_data: bytes) -> str:
        """
        Generate caption for image using Gemini 2.5 Flash via Replicate
        
        Args:
            image_data: Image bytes
            
        Returns:
            Caption text
        """
        try:
            # Convert bytes to base64 data URI
            image = Image.open(BytesIO(image_data))
            buffered = BytesIO()
            image.save(buffered, format="PNG")
            img_str = base64.b64encode(buffered.getvalue()).decode()
            data_uri = f"data:image/png;base64,{img_str}"
            
            output = self.client.run(
                "google-deepmind/gemini-2.0-flash-001",
                input={
                    "prompt": "Describe this fashion image in detail. Focus on: garment type, style, colors, fabric/texture, silhouette, design elements, mood/aesthetic. Be specific and concise.",
                    "image": data_uri,
                    "temperature": 0.7,
                    "max_tokens": 200
                }
            )
            
            # Extract text from output
            if isinstance(output, list):
                return " ".join(str(item) for item in output)
            else:
                return str(output)
                
        except Exception as e:
            print(f"Error generating caption: {e}")
            return "Unable to generate caption"
    
    async def analyze_fashion_attributes(self, image_data: bytes) -> dict:
        """
        Extract detailed fashion attributes using Gemini
        
        Args:
            image_data: Image bytes
            
        Returns:
            Dictionary with fashion attributes
        """
        try:
            image = Image.open(BytesIO(image_data))
            buffered = BytesIO()
            image.save(buffered, format="PNG")
            img_str = base64.b64encode(buffered.getvalue()).decode()
            data_uri = f"data:image/png;base64,{img_str}"
            
            prompt = """Analyze this fashion image and provide attributes in this exact format:
Garment Type: [e.g., dress, jacket, pants]
Colors: [list main colors]
Fabric: [e.g., cotton, silk, denim]
Style: [e.g., minimalist, avant-garde, streetwear]
Season: [spring, summer, fall, winter]
Occasion: [casual, formal, evening]
Key Details: [unique design elements]

Be specific and concise."""
            
            output = self.client.run(
                "google-deepmind/gemini-2.0-flash-001",
                input={
                    "prompt": prompt,
                    "image": data_uri,
                    "temperature": 0.5,
                    "max_tokens": 300
                }
            )
            
            # Parse output into structured data
            text = str(output) if not isinstance(output, list) else " ".join(str(item) for item in output)
            
            attributes = {
                "garment_type": [],
                "colors": [],
                "fabric": [],
                "style": [],
                "season": [],
                "occasion": [],
                "details": []
            }
            
            # Simple parsing (you can enhance this)
            lines = text.split('\n')
            for line in lines:
                line = line.strip()
                if line.startswith('Garment Type:'):
                    attributes['garment_type'] = [line.split(':', 1)[1].strip()]
                elif line.startswith('Colors:'):
                    colors = line.split(':', 1)[1].strip()
                    attributes['colors'] = [c.strip() for c in colors.split(',')]
                elif line.startswith('Fabric:'):
                    attributes['fabric'] = [line.split(':', 1)[1].strip()]
                elif line.startswith('Style:'):
                    attributes['style'] = [line.split(':', 1)[1].strip()]
                elif line.startswith('Season:'):
                    attributes['season'] = [line.split(':', 1)[1].strip()]
                elif line.startswith('Occasion:'):
                    attributes['occasion'] = [line.split(':', 1)[1].strip()]
                elif line.startswith('Key Details:'):
                    attributes['details'] = [line.split(':', 1)[1].strip()]
            
            return attributes
            
        except Exception as e:
            print(f"Error analyzing fashion attributes: {e}")
            return {
                "garment_type": [],
                "colors": [],
                "fabric": [],
                "style": [],
                "season": [],
                "occasion": [],
                "details": []
            }
    
    async def extract_style_labels(self, image_data: bytes) -> List[dict]:
        """
        Extract style labels with confidence scores
        
        Args:
            image_data: Image bytes
            
        Returns:
            List of dicts with label and confidence
        """
        try:
            image = Image.open(BytesIO(image_data))
            buffered = BytesIO()
            image.save(buffered, format="PNG")
            img_str = base64.b64encode(buffered.getvalue()).decode()
            data_uri = f"data:image/png;base64,{img_str}"
            
            prompt = """Identify the fashion style of this image. Choose up to 5 most relevant style labels from:
minimalist, maximalist, avant-garde, streetwear, haute-couture, casual, formal, bohemian, vintage, 
modern, classic, edgy, romantic, sporty, preppy, grunge, punk, gothic, western, nautical, 
tropical, urban, athletic, elegant, chic, sophisticated

For each label, rate confidence as high/medium/low."""
            
            output = self.client.run(
                "google-deepmind/gemini-2.0-flash-001",
                input={
                    "prompt": prompt,
                    "image": data_uri,
                    "temperature": 0.3,
                    "max_tokens": 150
                }
            )
            
            text = str(output) if not isinstance(output, list) else " ".join(str(item) for item in output)
            
            # Parse style labels
            labels = []
            style_terms = [
                "minimalist", "maximalist", "avant-garde", "streetwear", "haute-couture",
                "casual", "formal", "bohemian", "vintage", "modern", "classic", "edgy",
                "romantic", "sporty", "preppy", "grunge", "punk", "gothic", "western",
                "nautical", "tropical", "urban", "athletic", "elegant", "chic", "sophisticated"
            ]
            
            text_lower = text.lower()
            for term in style_terms:
                if term in text_lower:
                    # Estimate confidence based on context
                    if "high" in text_lower.split(term)[0][-20:]:
                        confidence = 0.9
                    elif "medium" in text_lower.split(term)[0][-20:]:
                        confidence = 0.7
                    elif "low" in text_lower.split(term)[0][-20:]:
                        confidence = 0.5
                    else:
                        confidence = 0.8
                    
                    labels.append({
                        "label": term,
                        "confidence": confidence
                    })
            
            return labels[:5]  # Top 5 labels
            
        except Exception as e:
            print(f"Error extracting style labels: {e}")
            return []

# Global instance
_replicate_service = None

def get_replicate_service(api_token: str = None) -> ReplicateService:
    """Get or create ReplicateService instance"""
    global _replicate_service
    if _replicate_service is None:
        if api_token is None:
            api_token = os.getenv("REPLICATE_API_TOKEN")
        _replicate_service = ReplicateService(api_token)
    return _replicate_service

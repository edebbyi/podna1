import torch
import clip
from PIL import Image
from io import BytesIO
import numpy as np
from typing import List, Tuple
import os

class EmbeddingsService:
    def __init__(self, device: str = None):
        """
        Initialize CLIP model for embeddings
        
        Args:
            device: Device to run model on (cuda/cpu)
        """
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        # Load CLIP model
        self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)
        self.model.eval()
    
    async def generate_embedding(self, image: Image.Image) -> np.ndarray:
        """
        Generate CLIP embedding for a single image
        
        Args:
            image: PIL Image
            
        Returns:
            Numpy array of embedding (512-dim)
        """
        try:
            # Preprocess and encode
            image_input = self.preprocess(image).unsqueeze(0).to(self.device)
            
            with torch.no_grad():
                image_features = self.model.encode_image(image_input)
                # Normalize
                image_features /= image_features.norm(dim=-1, keepdim=True)
            
            # Convert to numpy
            embedding = image_features.cpu().numpy()[0]
            return embedding
            
        except Exception as e:
            print(f"Error generating embedding: {e}")
            raise
    
    async def generate_embedding_from_bytes(self, image_data: bytes) -> np.ndarray:
        """
        Generate CLIP embedding from image bytes
        
        Args:
            image_data: Image bytes
            
        Returns:
            Numpy array of embedding (512-dim)
        """
        image = Image.open(BytesIO(image_data))
        if image.mode != 'RGB':
            image = image.convert('RGB')
        return await self.generate_embedding(image)
    
    async def batch_generate_embeddings(
        self, 
        images: List[Image.Image],
        batch_size: int = 32
    ) -> List[np.ndarray]:
        """
        Generate embeddings for multiple images in batches
        
        Args:
            images: List of PIL Images
            batch_size: Number of images to process at once
            
        Returns:
            List of numpy arrays (embeddings)
        """
        try:
            embeddings = []
            
            for i in range(0, len(images), batch_size):
                batch = images[i:i + batch_size]
                
                # Preprocess batch
                batch_input = torch.stack([
                    self.preprocess(img) for img in batch
                ]).to(self.device)
                
                with torch.no_grad():
                    batch_features = self.model.encode_image(batch_input)
                    # Normalize
                    batch_features /= batch_features.norm(dim=-1, keepdim=True)
                
                # Convert to numpy and add to list
                batch_embeddings = batch_features.cpu().numpy()
                embeddings.extend(batch_embeddings)
            
            return embeddings
            
        except Exception as e:
            print(f"Error in batch embedding generation: {e}")
            raise
    
    async def compute_similarity(
        self, 
        embedding1: np.ndarray, 
        embedding2: np.ndarray
    ) -> float:
        """
        Compute cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding
            embedding2: Second embedding
            
        Returns:
            Similarity score (0-1)
        """
        # Cosine similarity
        similarity = np.dot(embedding1, embedding2)
        return float(similarity)
    
    async def find_similar_embeddings(
        self, 
        query_embedding: np.ndarray,
        database_embeddings: List[np.ndarray],
        top_k: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Find most similar embeddings in database
        
        Args:
            query_embedding: Query embedding
            database_embeddings: List of database embeddings
            top_k: Number of results to return
            
        Returns:
            List of (index, similarity_score) tuples
        """
        try:
            # Compute similarities
            similarities = [
                (i, await self.compute_similarity(query_embedding, db_emb))
                for i, db_emb in enumerate(database_embeddings)
            ]
            
            # Sort by similarity (descending)
            similarities.sort(key=lambda x: x[1], reverse=True)
            
            return similarities[:top_k]
            
        except Exception as e:
            print(f"Error finding similar embeddings: {e}")
            return []
    
    async def encode_text(self, text: str) -> np.ndarray:
        """
        Encode text using CLIP text encoder
        
        Args:
            text: Text to encode
            
        Returns:
            Numpy array of text embedding
        """
        try:
            text_input = clip.tokenize([text]).to(self.device)
            
            with torch.no_grad():
                text_features = self.model.encode_text(text_input)
                # Normalize
                text_features /= text_features.norm(dim=-1, keepdim=True)
            
            return text_features.cpu().numpy()[0]
            
        except Exception as e:
            print(f"Error encoding text: {e}")
            raise
    
    async def search_by_text(
        self,
        text_query: str,
        database_embeddings: List[np.ndarray],
        top_k: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Search images using text query
        
        Args:
            text_query: Text description
            database_embeddings: List of image embeddings
            top_k: Number of results
            
        Returns:
            List of (index, similarity_score) tuples
        """
        text_embedding = await self.encode_text(text_query)
        return await self.find_similar_embeddings(
            text_embedding, 
            database_embeddings, 
            top_k
        )

# Global instance
_embeddings_service = None

def get_embeddings_service(device: str = None) -> EmbeddingsService:
    """Get or create EmbeddingsService instance"""
    global _embeddings_service
    if _embeddings_service is None:
        _embeddings_service = EmbeddingsService(device)
    return _embeddings_service

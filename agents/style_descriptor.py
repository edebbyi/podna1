"""
Style Descriptor Agent - Extracts and analyzes fashion style labels
"""
from typing import List, Dict
from backend.services.replicate_service import get_replicate_service
from collections import Counter
import numpy as np

class StyleDescriptorAgent:
    def __init__(self, replicate_api_token: str):
        self.replicate = get_replicate_service(replicate_api_token)
    
    async def extract_style_labels(
        self,
        image_data: bytes,
        top_k: int = 5
    ) -> List[Dict[str, float]]:
        """
        Extract style labels from a single image
        
        Args:
            image_data: Image bytes
            top_k: Number of top labels to return
            
        Returns:
            List of dicts with 'label' and 'confidence'
        """
        try:
            labels = await self.replicate.extract_style_labels(image_data)
            # Sort by confidence and return top k
            labels_sorted = sorted(labels, key=lambda x: x['confidence'], reverse=True)
            return labels_sorted[:top_k]
        except Exception as e:
            print(f"Error extracting style labels: {e}")
            return []
    
    async def analyze_portfolio_styles(
        self,
        images_data: List[bytes]
    ) -> Dict:
        """
        Analyze style patterns across entire portfolio
        
        Args:
            images_data: List of image bytes
            
        Returns:
            Style profile with dominant styles, distribution, etc.
        """
        try:
            all_labels = []
            
            # Extract labels from all images
            for image_data in images_data:
                labels = await self.extract_style_labels(image_data, top_k=5)
                all_labels.extend([label['label'] for label in labels])
            
            # Count occurrences
            label_counts = Counter(all_labels)
            total_labels = len(all_labels)
            
            # Calculate statistics
            top_styles = [
                {
                    'label': label,
                    'count': count,
                    'percentage': (count / total_labels) * 100,
                    'confidence': count / len(images_data)  # Average per image
                }
                for label, count in label_counts.most_common(10)
            ]
            
            # Identify dominant style family
            if top_styles:
                dominant_style = top_styles[0]['label']
                dominant_percentage = top_styles[0]['percentage']
            else:
                dominant_style = "undefined"
                dominant_percentage = 0.0
            
            # Classify style diversity
            diversity = self._calculate_diversity(label_counts)
            
            return {
                'top_styles': top_styles,
                'dominant_style': dominant_style,
                'dominant_percentage': dominant_percentage,
                'diversity_score': diversity,
                'total_unique_styles': len(label_counts),
                'style_distribution': dict(label_counts)
            }
            
        except Exception as e:
            print(f"Error analyzing portfolio styles: {e}")
            return {
                'top_styles': [],
                'dominant_style': 'undefined',
                'dominant_percentage': 0.0,
                'diversity_score': 0.0,
                'total_unique_styles': 0,
                'style_distribution': {}
            }
    
    def _calculate_diversity(self, label_counts: Counter) -> float:
        """
        Calculate style diversity using Shannon entropy
        
        Args:
            label_counts: Counter of style labels
            
        Returns:
            Diversity score (0-1)
        """
        if not label_counts:
            return 0.0
        
        total = sum(label_counts.values())
        probabilities = [count / total for count in label_counts.values()]
        
        # Shannon entropy
        entropy = -sum(p * np.log2(p) if p > 0 else 0 for p in probabilities)
        
        # Normalize to 0-1
        max_entropy = np.log2(len(label_counts)) if len(label_counts) > 1 else 1
        normalized = entropy / max_entropy if max_entropy > 0 else 0
        
        return float(normalized)
    
    async def compare_styles(
        self,
        image1_data: bytes,
        image2_data: bytes
    ) -> Dict:
        """
        Compare styles between two images
        
        Args:
            image1_data: First image bytes
            image2_data: Second image bytes
            
        Returns:
            Comparison results with similarity score
        """
        try:
            labels1 = await self.extract_style_labels(image1_data)
            labels2 = await self.extract_style_labels(image2_data)
            
            # Extract label sets
            set1 = set(label['label'] for label in labels1)
            set2 = set(label['label'] for label in labels2)
            
            # Calculate Jaccard similarity
            intersection = len(set1 & set2)
            union = len(set1 | set2)
            similarity = intersection / union if union > 0 else 0.0
            
            common_styles = list(set1 & set2)
            unique_to_1 = list(set1 - set2)
            unique_to_2 = list(set2 - set1)
            
            return {
                'similarity_score': similarity,
                'common_styles': common_styles,
                'unique_to_image1': unique_to_1,
                'unique_to_image2': unique_to_2,
                'styles_image1': [label['label'] for label in labels1],
                'styles_image2': [label['label'] for label in labels2]
            }
            
        except Exception as e:
            print(f"Error comparing styles: {e}")
            return {
                'similarity_score': 0.0,
                'common_styles': [],
                'unique_to_image1': [],
                'unique_to_image2': [],
                'styles_image1': [],
                'styles_image2': []
            }

def create_style_descriptor_agent(replicate_api_token: str) -> StyleDescriptorAgent:
    """Factory function to create StyleDescriptorAgent"""
    return StyleDescriptorAgent(replicate_api_token)

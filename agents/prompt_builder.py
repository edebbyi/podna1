"""
Prompt Builder Agent - Generate prompts using style profile and RL
Uses epsilon-greedy bandit strategy for exploration vs exploitation
"""

import random
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from loguru import logger

from core.config import settings
from models.database import StyleProfile, Prompt, Feedback, FeedbackType

class PromptBuilderAgent:
    """
    Agent for building prompts based on style profile
    Implements epsilon-greedy bandit for continuous improvement
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.epsilon = settings.EPSILON
    
    async def build_prompts(
        self,
        user_id: UUID,
        style_profile: StyleProfile,
        mode: str,
        constraints: Optional[Dict[str, Any]] = None,
        count: int = 12
    ) -> List[Dict[str, Any]]:
        """
        Build prompts for image generation
        
        Args:
            user_id: User ID
            style_profile: User's style profile
            mode: 'exploratory' or 'targeted'
            constraints: Optional specific constraints (color, garment, etc.)
            count: Number of prompts to generate
            
        Returns:
            List of prompt dictionaries with text and metadata
        """
        
        prompts = []
        
        for i in range(count):
            # Epsilon-greedy: explore vs exploit
            if random.random() < self.epsilon:
                # Exploration: try variations
                prompt_data = self._generate_exploratory_prompt(
                    style_profile, constraints
                )
            else:
                # Exploitation: use best-known patterns
                prompt_data = self._generate_exploitative_prompt(
                    user_id, style_profile, constraints
                )
            
            # Save prompt to database
            prompt = Prompt(
                user_id=user_id,
                text=prompt_data['text'],
                json_spec=prompt_data['spec'],
                weights=prompt_data['weights']
            )
            self.db.add(prompt)
            self.db.commit()
            self.db.refresh(prompt)
            
            prompts.append({
                'prompt_id': prompt.id,
                'prompt': prompt_data
            })
        
        return prompts
    
    def _generate_exploratory_prompt(
        self,
        style_profile: StyleProfile,
        constraints: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate an exploratory prompt with variations"""
        
        clusters = style_profile.clusters
        if not clusters:
            raise ValueError("Style profile has no clusters")
        
        # Pick a random cluster (weighted by confidence)
        cluster = random.choices(
            clusters,
            weights=[c.get('weight', 1.0) for c in clusters]
        )[0]
        
        # Get distributions
        garments = style_profile.garment_distribution or {}
        colors = style_profile.color_distribution or {}
        fabrics = style_profile.fabric_distribution or {}
        
        # Sample from distributions with some randomness
        garment = self._sample_with_exploration(garments)
        color_palette = self._sample_colors(colors, n=2)
        fabric = self._sample_with_exploration(fabrics)
        
        # Build spec
        spec = {
            'cluster': cluster['name'],
            'garment_type': garment,
            'color_palette': color_palette,
            'fabric': fabric,
            'style': cluster.get('signature', [])[:3]
        }
        
        # Apply constraints if provided
        if constraints:
            spec.update(constraints)
        
        # Render text prompt
        text = self._render_prompt(spec, style_profile)
        
        return {
            'text': text,
            'spec': spec,
            'weights': {'exploration': 1.0}
        }
    
    def _generate_exploitative_prompt(
        self,
        user_id: UUID,
        style_profile: StyleProfile,
        constraints: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate prompt based on best-performing patterns"""
        
        # Get top-performing prompts
        top_prompts = self._get_top_prompts(user_id, limit=10)
        
        if not top_prompts:
            # Fall back to exploratory if no history
            return self._generate_exploratory_prompt(style_profile, constraints)
        
        # Pick best prompt and create variation
        best_prompt = random.choice(top_prompts)
        spec = best_prompt.json_spec.copy() if best_prompt.json_spec else {}
        
        # Apply constraints
        if constraints:
            spec.update(constraints)
        
        # Render text
        text = self._render_prompt(spec, style_profile)
        
        return {
            'text': text,
            'spec': spec,
            'weights': {'exploitation': 1.0, 'base_score': best_prompt.score or 0.5}
        }
    
    def _get_top_prompts(self, user_id: UUID, limit: int = 10) -> List[Prompt]:
        """Get top-performing prompts based on like rate"""
        
        # Query prompts with their like rates
        prompts = self.db.query(Prompt).filter(
            Prompt.user_id == user_id,
            Prompt.score.isnot(None)
        ).order_by(Prompt.score.desc()).limit(limit).all()
        
        return prompts
    
    def _sample_with_exploration(
        self,
        distribution: Dict[str, float],
        temperature: float = 1.5
    ) -> str:
        """Sample from distribution with exploration via temperature"""
        
        if not distribution:
            return "unknown"
        
        items = list(distribution.keys())
        weights = [v ** (1.0 / temperature) for v in distribution.values()]
        
        return random.choices(items, weights=weights)[0]
    
    def _sample_colors(
        self,
        color_distribution: Dict[str, float],
        n: int = 2
    ) -> List[str]:
        """Sample n colors from distribution"""
        
        if not color_distribution:
            return ["neutral", "accent"]
        
        items = list(color_distribution.keys())
        weights = list(color_distribution.values())
        
        # Sample without replacement if possible
        k = min(n, len(items))
        colors = random.choices(items, weights=weights, k=k)
        
        return colors
    
    def _render_prompt(
        self,
        spec: Dict[str, Any],
        style_profile: StyleProfile
    ) -> str:
        """Render specification into text prompt for Imagen"""
        
        # Get style context
        cluster_name = spec.get('cluster', 'modern')
        garment = spec.get('garment_type', 'garment')
        colors = spec.get('color_palette', ['neutral'])
        fabric = spec.get('fabric', 'premium fabric')
        style_keywords = spec.get('style', [])
        
        # Get additional details from spec
        silhouette = spec.get('silhouette', 'tailored')
        fit = spec.get('fit', 'modern')
        sleeve = spec.get('sleeve_length', '')
        neckline = spec.get('neckline', '')
        
        # Build prompt template
        parts = []
        
        # Style context
        parts.append(f"in the signature '{cluster_name}' aesthetic")
        
        # Main garment description
        garment_desc = f"{silhouette} {garment}"
        if sleeve:
            garment_desc += f" with {sleeve} sleeves"
        if neckline:
            garment_desc += f" and {neckline}"
        parts.append(garment_desc)
        
        # Fabric and finish
        parts.append(f"crafted from {fabric}")
        
        # Color palette
        color_str = " and ".join(colors)
        parts.append(f"in {color_str} palette")
        
        # Style keywords
        if style_keywords:
            parts.append(f"embodying {', '.join(style_keywords[:2])}")
        
        # Technical details
        parts.append("soft directional lighting at 45 degrees")
        parts.append("3/4 front camera angle at eye level")
        parts.append("clean minimal studio background")
        parts.append("modern editorial fashion photography style")
        
        # Join with commas and semicolons for structure
        prompt = ", ".join(parts[:4]) + "; " + ", ".join(parts[4:])
        
        return prompt

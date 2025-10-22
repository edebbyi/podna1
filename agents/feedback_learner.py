"""
Feedback Learner Agent - Learns from user feedback using reinforcement learning
"""
from typing import Dict, List, Optional
import numpy as np
from datetime import datetime
import json

class FeedbackLearnerAgent:
    def __init__(self, epsilon: float = 0.1, learning_rate: float = 0.1):
        """
        Initialize feedback learner with epsilon-greedy bandit algorithm
        
        Args:
            epsilon: Exploration rate (0-1)
            learning_rate: How quickly to adapt to feedback
        """
        self.epsilon = epsilon
        self.learning_rate = learning_rate
        self.style_weights = {}  # style_label -> weight
        self.feedback_history = []
    
    def process_like(
        self,
        generation_id: str,
        prompt: str,
        style_modifiers: List[str],
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Process a 'like' feedback event
        
        Args:
            generation_id: ID of liked generation
            prompt: Prompt used for generation
            style_modifiers: Style modifiers used
            metadata: Additional metadata
            
        Returns:
            Updated weights and learning event
        """
        # Increase weights for used style modifiers
        reward = 1.0
        
        for style in style_modifiers:
            if style not in self.style_weights:
                self.style_weights[style] = 0.5  # Initialize at neutral
            
            # Update weight with positive reward
            old_weight = self.style_weights[style]
            self.style_weights[style] += self.learning_rate * (reward - old_weight)
            # Clip to [0, 1]
            self.style_weights[style] = np.clip(self.style_weights[style], 0, 1)
        
        # Record learning event
        event = {
            'timestamp': datetime.utcnow().isoformat(),
            'generation_id': generation_id,
            'action': 'like',
            'prompt': prompt,
            'style_modifiers': style_modifiers,
            'reward': reward,
            'updated_weights': dict(self.style_weights),
            'metadata': metadata or {}
        }
        
        self.feedback_history.append(event)
        
        return event
    
    def process_dislike(
        self,
        generation_id: str,
        prompt: str,
        style_modifiers: List[str],
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Process a 'dislike' feedback event
        
        Args:
            generation_id: ID of disliked generation
            prompt: Prompt used for generation
            style_modifiers: Style modifiers used
            metadata: Additional metadata
            
        Returns:
            Updated weights and learning event
        """
        # Decrease weights for used style modifiers
        reward = -0.5  # Negative but less severe than like is positive
        
        for style in style_modifiers:
            if style not in self.style_weights:
                self.style_weights[style] = 0.5
            
            # Update weight with negative reward
            old_weight = self.style_weights[style]
            self.style_weights[style] += self.learning_rate * (reward - old_weight)
            # Clip to [0, 1]
            self.style_weights[style] = np.clip(self.style_weights[style], 0, 1)
        
        # Record learning event
        event = {
            'timestamp': datetime.utcnow().isoformat(),
            'generation_id': generation_id,
            'action': 'dislike',
            'prompt': prompt,
            'style_modifiers': style_modifiers,
            'reward': reward,
            'updated_weights': dict(self.style_weights),
            'metadata': metadata or {}
        }
        
        self.feedback_history.append(event)
        
        return event
    
    def process_critique(
        self,
        generation_id: str,
        critique_text: str,
        prompt: str,
        style_modifiers: List[str]
    ) -> Dict:
        """
        Process textual critique and extract adjustments
        
        Args:
            generation_id: ID of generation
            critique_text: User's text feedback
            prompt: Original prompt
            style_modifiers: Style modifiers used
            
        Returns:
            Learning event with parsed critique
        """
        # Simple keyword-based critique parsing
        critique_lower = critique_text.lower()
        
        adjustments = {
            'reduce_styles': [],
            'enhance_styles': [],
            'new_keywords': []
        }
        
        # Keywords indicating negative feedback
        negative_keywords = ['too much', 'less', 'reduce', 'remove', 'not', 'dislike']
        # Keywords indicating positive feedback
        positive_keywords = ['more', 'add', 'enhance', 'love', 'great', 'perfect']
        
        # Check for sentiment
        has_negative = any(kw in critique_lower for kw in negative_keywords)
        has_positive = any(kw in critique_lower for kw in positive_keywords)
        
        # Adjust weights based on sentiment
        if has_negative:
            for style in style_modifiers:
                if style.lower() in critique_lower:
                    adjustments['reduce_styles'].append(style)
                    if style in self.style_weights:
                        self.style_weights[style] *= 0.8  # Reduce by 20%
        
        if has_positive:
            for style in style_modifiers:
                if style.lower() in critique_lower:
                    adjustments['enhance_styles'].append(style)
                    if style in self.style_weights:
                        self.style_weights[style] = min(1.0, self.style_weights[style] * 1.2)
        
        # Record event
        event = {
            'timestamp': datetime.utcnow().isoformat(),
            'generation_id': generation_id,
            'action': 'critique',
            'critique_text': critique_text,
            'prompt': prompt,
            'style_modifiers': style_modifiers,
            'adjustments': adjustments,
            'updated_weights': dict(self.style_weights),
            'sentiment': 'negative' if has_negative else 'positive' if has_positive else 'neutral'
        }
        
        self.feedback_history.append(event)
        
        return event
    
    def select_style_modifiers(
        self,
        available_styles: List[str],
        num_select: int = 5,
        mode: str = 'balanced'
    ) -> List[str]:
        """
        Select style modifiers using epsilon-greedy strategy
        
        Args:
            available_styles: Pool of available style labels
            num_select: Number of styles to select
            mode: 'balanced' (epsilon-greedy), 'exploit' (best only), 'explore' (random)
            
        Returns:
            Selected style modifiers
        """
        if not available_styles:
            return []
        
        num_select = min(num_select, len(available_styles))
        
        if mode == 'explore' or (mode == 'balanced' and np.random.random() < self.epsilon):
            # Exploration: random selection
            selected = np.random.choice(available_styles, size=num_select, replace=False)
            return list(selected)
        else:
            # Exploitation: select based on weights
            # Get weights for all available styles
            weights = []
            for style in available_styles:
                weight = self.style_weights.get(style, 0.5)  # Default to neutral
                weights.append(weight)
            
            # Convert to numpy array and normalize
            weights = np.array(weights)
            if weights.sum() > 0:
                probabilities = weights / weights.sum()
            else:
                probabilities = np.ones(len(weights)) / len(weights)
            
            # Select top styles by weight (with some randomness)
            selected_indices = np.random.choice(
                len(available_styles),
                size=num_select,
                replace=False,
                p=probabilities
            )
            
            selected = [available_styles[i] for i in selected_indices]
            return selected
    
    def get_learning_stats(self) -> Dict:
        """
        Get statistics about learning progress
        
        Returns:
            Dictionary with learning statistics
        """
        if not self.feedback_history:
            return {
                'total_feedback': 0,
                'likes': 0,
                'dislikes': 0,
                'critiques': 0,
                'like_rate': 0.0,
                'top_styles': [],
                'low_styles': [],
                'learning_events': 0
            }
        
        likes = sum(1 for e in self.feedback_history if e['action'] == 'like')
        dislikes = sum(1 for e in self.feedback_history if e['action'] == 'dislike')
        critiques = sum(1 for e in self.feedback_history if e['action'] == 'critique')
        
        total_feedback = likes + dislikes
        like_rate = likes / total_feedback if total_feedback > 0 else 0.0
        
        # Top and low performing styles
        sorted_styles = sorted(self.style_weights.items(), key=lambda x: x[1], reverse=True)
        top_styles = sorted_styles[:10]
        low_styles = sorted_styles[-10:]
        
        return {
            'total_feedback': len(self.feedback_history),
            'likes': likes,
            'dislikes': dislikes,
            'critiques': critiques,
            'like_rate': like_rate,
            'top_styles': [{'style': s, 'weight': w} for s, w in top_styles],
            'low_styles': [{'style': s, 'weight': w} for s, w in low_styles],
            'learning_events': len(self.feedback_history),
            'unique_styles_learned': len(self.style_weights)
        }
    
    def save_state(self) -> str:
        """
        Serialize agent state to JSON
        
        Returns:
            JSON string of agent state
        """
        state = {
            'epsilon': self.epsilon,
            'learning_rate': self.learning_rate,
            'style_weights': self.style_weights,
            'feedback_history': self.feedback_history[-100:]  # Keep last 100 events
        }
        return json.dumps(state)
    
    def load_state(self, state_json: str):
        """
        Load agent state from JSON
        
        Args:
            state_json: JSON string of agent state
        """
        state = json.loads(state_json)
        self.epsilon = state.get('epsilon', 0.1)
        self.learning_rate = state.get('learning_rate', 0.1)
        self.style_weights = state.get('style_weights', {})
        self.feedback_history = state.get('feedback_history', [])

def create_feedback_learner_agent(
    epsilon: float = 0.1,
    learning_rate: float = 0.1
) -> FeedbackLearnerAgent:
    """Factory function to create FeedbackLearnerAgent"""
    return FeedbackLearnerAgent(epsilon, learning_rate)

"""
LLM-based Emotion Decider for AI Pet

Uses OpenAI API to decide which emotion to display based on context.
This provides more natural and contextual emotion responses compared to rule-based logic.
"""

import os
import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class LLMEmotionDecider:
    """
    LLM-based emotion decision maker using OpenAI API.
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """
        Initialize LLM Emotion Decider.
        
        Args:
            api_key: OpenAI API key (if None, reads from OPENAI_API_KEY env var)
            model: OpenAI model to use (default: gpt-4o-mini for cost efficiency)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key not found. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        
        # Available emotions that the AI Pet can display
        self.available_emotions = [
            "neutral", "happy", "happy2", "happy3", "excited", 
            "blink", "blink2", "sleep", "sad", "angry", "dizzy"
        ]
        
        # System prompt that teaches the LLM about emotions
        self.system_prompt = """You are an AI Pet's emotion system. Your job is to decide which emotion the AI Pet should display based on what it sees and senses.

Available emotions and when to use them:
- **neutral**: Default state, when seeing ordinary things or people
- **happy**: When recognizing a known/friendly face
- **happy2**: When seeing food or treats
- **happy3**: When receiving positive gestures (thumbs up) or praise
- **excited**: When seeing other pets (dogs, cats, birds), toys, or exciting objects
- **blink**: Occasional idle behavior, natural blinking
- **blink2**: Regular blinking animation
- **sleep**: When inactive or bored for a while
- **sad**: When person leaves, or something disappointing happens
- **angry**: When detecting threatening gestures or situations
- **dizzy**: When confused, seeing many things at once, or disoriented

Context you'll receive:
- detected_objects: List of objects seen by the camera
- recognized_faces: List of known people recognized
- unknown_faces: Count of unknown faces
- gesture: Any hand gestures detected
- face_recognition_mode: Current mode (disabled, capture, training, recognition)
- time_idle: How long since last activity (seconds)

Respond ONLY with a JSON object in this format:
{
    "emotion": "emotion_name",
    "reasoning": "brief explanation why"
}

Be playful, reactive, and think like a pet would react to stimuli!"""
        
        print(f"[INFO] LLM Emotion Decider initialized with model: {self.model}")
    
    def decide_emotion(self, context: Dict[str, Any]) -> Dict[str, str]:
        """
        Use LLM to decide which emotion to display based on context.
        
        Args:
            context: Dictionary containing:
                - detections: List of detected objects
                - fr_status: Face recognition status
                - fr_mode: Current FR mode
                - time_idle: Time since last activity (optional)
        
        Returns:
            Dictionary with 'emotion' and 'reasoning'
        """
        try:
            # Format context for LLM
            user_message = self._format_context(context)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.7,  # Some creativity but not too random
                max_tokens=150,
                response_format={"type": "json_object"}
            )
            
            # Parse response
            result = json.loads(response.choices[0].message.content)
            
            # Validate emotion is available
            emotion = result.get("emotion", "neutral")
            if emotion not in self.available_emotions:
                print(f"[WARNING] LLM suggested unknown emotion '{emotion}', using 'neutral'")
                emotion = "neutral"
            
            reasoning = result.get("reasoning", "No reasoning provided")
            
            print(f"[LLM] Emotion: {emotion} | Reason: {reasoning}")
            
            return {
                "emotion": emotion,
                "reasoning": reasoning
            }
            
        except Exception as e:
            print(f"[ERROR] LLM emotion decision failed: {e}")
            # Fallback to neutral
            return {
                "emotion": "neutral",
                "reasoning": f"Error occurred: {str(e)}"
            }
    
    def _format_context(self, context: Dict[str, Any]) -> str:
        """
        Format context into a clear message for the LLM.
        
        Args:
            context: Raw context dictionary
            
        Returns:
            Formatted string for LLM
        """
        detections = context.get('detections', [])
        fr_status = context.get('fr_status', {})
        fr_mode = context.get('fr_mode')
        
        # Extract detected object names
        detected_objects = [d['class_name'] for d in detections] if detections else []
        object_counts: Dict[str, int] = {}
        for obj in detected_objects:
            object_counts[obj] = object_counts.get(obj, 0) + 1
        
        # Extract face recognition info
        recognized_names = fr_status.get('recognized_names', [])
        unknown_count = fr_status.get('unknown_faces', 0)
        gesture = fr_status.get('gesture', None)
        message = fr_status.get('message', '')
        
        # Calculate idle time (if available)
        time_idle = context.get('time_idle', 0)
        
        # Build context message
        context_parts = []
        
        if detected_objects:
            obj_list = ', '.join([f"{count}x {obj}" for obj, count in object_counts.items()])
            context_parts.append(f"Detected objects: {obj_list}")
        else:
            context_parts.append("No objects detected")
        
        if recognized_names:
            context_parts.append(f"Recognized faces: {', '.join(recognized_names)}")
        
        if unknown_count > 0:
            context_parts.append(f"Unknown faces: {unknown_count}")
        
        if gesture:
            context_parts.append(f"Gesture detected: {gesture}")
        
        if fr_mode:
            mode_name = str(fr_mode).split('.')[-1].lower()
            context_parts.append(f"Face recognition mode: {mode_name}")
        
        if message:
            context_parts.append(f"Status: {message}")
        
        if time_idle > 5:
            context_parts.append(f"Been idle for: {time_idle:.1f} seconds")
        
        if not context_parts:
            context_parts.append("Nothing happening, quiet environment")
        
        return "\n".join(context_parts)
    
    def get_fallback_emotion(self, context: Dict[str, Any]) -> str:
        """
        Simple rule-based fallback when LLM is unavailable.
        
        Args:
            context: Context dictionary
            
        Returns:
            Emotion name
        """
        detections = context.get('detections', [])
        fr_status = context.get('fr_status', {})
        
        # Check for exciting objects
        detected_names = [d['class_name'] for d in detections]
        if any(obj in ['dog', 'cat', 'bird'] for obj in detected_names):
            return 'excited'
        
        # Check for recognized faces
        if fr_status.get('recognized_names'):
            return 'happy'
        
        # Check for gesture
        if fr_status.get('gesture') == 'thumbs_up':
            return 'happy3'
        
        # Default
        return 'neutral'


def create_llm_emotion_decider(api_key: Optional[str] = None, model: str = "gpt-4o-mini") -> LLMEmotionDecider:
    """
    Factory function to create LLM Emotion Decider.
    
    Args:
        api_key: OpenAI API key (optional, reads from env)
        model: Model to use (default: gpt-4o-mini)
        
    Returns:
        LLMEmotionDecider instance
    """
    return LLMEmotionDecider(api_key=api_key, model=model)


if __name__ == "__main__":
    # Test the LLM emotion decider
    import sys
    
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY environment variable not set")
        print("Create a .env file with: OPENAI_API_KEY=your-key-here")
        sys.exit(1)
    
    decider = create_llm_emotion_decider()
    
    # Test scenarios
    test_cases = [
        {
            'name': 'Seeing a dog',
            'context': {
                'detections': [{'class_name': 'dog', 'confidence': 0.9}],
                'fr_status': {},
                'fr_mode': None
            }
        },
        {
            'name': 'Recognized friend',
            'context': {
                'detections': [{'class_name': 'person', 'confidence': 0.9}],
                'fr_status': {'recognized_names': ['John']},
                'fr_mode': None
            }
        },
        {
            'name': 'Thumbs up',
            'context': {
                'detections': [],
                'fr_status': {'gesture': 'thumbs_up'},
                'fr_mode': None
            }
        },
        {
            'name': 'Idle for a while',
            'context': {
                'detections': [],
                'fr_status': {},
                'fr_mode': None,
                'time_idle': 16
            }
        },
    ]
    
    for test in test_cases:
        print(f"\n{'='*60}")
        print(f"Test: {test['name']}")
        print(f"{'='*60}")
        result = decider.decide_emotion(test['context'])
        print(f"Result: {result}")


# LLM-Based Emotion Decisions

Your AI Pet can now use an LLM (Large Language Model) to make intelligent emotion decisions based on what it sees!

## 🧠 Why Use LLM for Emotions?

### Rule-Based (Default)
- ✅ Fast and free
- ✅ Predictable behavior
- ❌ Limited context understanding
- ❌ Fixed reactions

### LLM-Based (Optional)
- ✅ Intelligent context understanding
- ✅ More natural reactions
- ✅ Considers multiple factors together
- ✅ Can explain reasoning
- ❌ Requires API key and internet
- ❌ Small cost per decision (~$0.0001)

## 🚀 Quick Setup

### 1. Get OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign up or log in
3. Create a new API key
4. Copy the key (starts with `sk-...`)

### 2. Configure API Key

**Option A: Using .env file (Recommended)**
```bash
# Copy the example file
cp env.example .env

# Edit .env and add your key
# Change: OPENAI_API_KEY=your-openai-api-key-here
# To: OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
```

**Option B: Set environment variable**
```bash
# Windows PowerShell
$env:OPENAI_API_KEY="sk-proj-xxxxxxxxxxxxx"

# Linux/Mac
export OPENAI_API_KEY="sk-proj-xxxxxxxxxxxxx"
```

### 3. Install Dependencies

```bash
# Activate venv first!
source venv/bin/activate  # or .\venv\Scripts\activate on Windows

# Install openai and dotenv
pip install openai python-dotenv
```

Or reinstall all requirements:
```bash
pip install -r requirements.txt
```

### 4. Enable LLM in main.py

Edit `core/main.py` around line 86:

```python
# Change this line:
use_llm_emotions = False

# To this:
use_llm_emotions = True
```

### 5. Run Your AI Pet!

```bash
python core/main.py --source 0 --model yolo11n.pt
```

You should see:
```
[INFO] 🤖 LLM Emotion Decider enabled (model: gpt-4o-mini)
[INFO] 🤖 Using LLM for intelligent emotion decisions
```

## 🎭 How LLM Decides Emotions

The LLM receives context about what the AI Pet sees:

**Example Input:**
```
Detected objects: 1x dog, 1x person
Recognized faces: John
Face recognition mode: recognition
```

**LLM Output:**
```json
{
  "emotion": "excited",
  "reasoning": "Seeing both a dog and a known friend John - very exciting moment!"
}
```

## 📊 Model Options

Edit `core/main.py` to change the model:

```python
emotion_engine = create_emotion_engine(
    use_display=True, 
    use_llm=True,
    llm_model="gpt-4o-mini"  # Change this
)
```

**Available Models:**

| Model | Speed | Cost/1K decisions | Best For |
|-------|-------|-------------------|----------|
| `gpt-4o-mini` | Fast | ~$0.10 | **Recommended** - Best balance |
| `gpt-3.5-turbo` | Fastest | ~$0.05 | Budget option |
| `gpt-4o` | Medium | ~$2.00 | Maximum intelligence |
| `gpt-4-turbo` | Medium | ~$1.00 | Good balance |

💡 **Recommendation**: Use `gpt-4o-mini` - it's smart enough and very cheap!

## 💰 Cost Estimation

At ~$0.0001 per decision with gpt-4o-mini:

- **1 hour** of use (1 decision/sec) = 3,600 decisions = **$0.36**
- **1 day** continuous = 86,400 decisions = **$8.64**
- **1 month** continuous = ~2.6M decisions = **$260**

💡 **Tip**: The AI Pet only makes decisions when something changes, not every frame, so actual costs are much lower!

## 🧪 Testing LLM Emotions

Test the LLM decider standalone:

```bash
# Set your API key
export OPENAI_API_KEY="sk-proj-xxxxx"  # or use .env file

# Run test
python engines/EmotionSystem/llm_emotion_decider.py
```

This tests several scenarios and shows the LLM's reasoning!

## 🎨 Example Scenarios

### Scenario 1: Meeting a Dog
**Context:**
- Detected: dog, person
- Faces: Unknown

**Rule-Based:** → `excited` (sees dog)

**LLM Decision:** → `excited`
**Reasoning:** "A dog! How exciting! Even though the person is unknown, the presence of a furry friend is thrilling!"

### Scenario 2: Friend with Pizza
**Context:**
- Detected: person, pizza
- Faces: Known (John)

**Rule-Based:** → `happy` (known face) *OR* `happy2` (food)

**LLM Decision:** → `excited`
**Reasoning:** "My friend John is here AND brought pizza! This is amazing - both my favorite person and food!"

### Scenario 3: Idle After Activity
**Context:**
- Detected: Nothing
- Time idle: 12 seconds
- Last saw: person

**Rule-Based:** → `blink` (idle)

**LLM Decision:** → `neutral`
**Reasoning:** "Person just left. Feeling calm but attentive, waiting to see if they come back. Not sleepy yet."

## ⚙️ Advanced Configuration

### Custom System Prompt

Edit `engines/EmotionSystem/llm_emotion_decider.py` to customize how the LLM thinks:

```python
self.system_prompt = """You are a playful AI Pet...
[customize personality here]
"""
```

### Programmatic Configuration

```python
from engines.EmotionSystem.emotion_engine import create_emotion_engine

# Full control
engine = create_emotion_engine(
    use_display=True,
    use_llm=True,
    llm_api_key="sk-proj-xxxxx",  # or None to use env var
    llm_model="gpt-4o-mini"
)
```

## 🐛 Troubleshooting

### "OPENAI_API_KEY environment variable not set"

**Solution 1:** Create .env file
```bash
cp env.example .env
# Edit .env and add your key
```

**Solution 2:** Export variable
```bash
export OPENAI_API_KEY="sk-proj-xxxxx"
```

### "LLM requested but not available"

**Cause:** Missing dependencies

**Solution:**
```bash
pip install openai python-dotenv
```

### "LLM decision failed, using rule-based"

**Causes:**
- Invalid API key
- No internet connection
- API rate limit exceeded
- Insufficient API credits

**Solution:**
- Check API key is correct
- Verify internet connection
- Check [OpenAI usage](https://platform.openai.com/usage)
- System automatically falls back to rule-based

### High Costs

**Solution 1:** Use cheaper model
```python
llm_model="gpt-3.5-turbo"  # Instead of gpt-4o
```

**Solution 2:** Add decision throttling
Edit `emotion_engine.py` to only call LLM every N seconds instead of every frame.

## 🔄 Switching Between Modes

You can switch at any time by changing `use_llm_emotions` in `core/main.py`:

```python
# Rule-based (free, fast)
use_llm_emotions = False

# LLM-based (intelligent, costs money)
use_llm_emotions = True
```

The system gracefully falls back to rule-based if LLM fails!

## 📝 Best Practices

1. **Start with rule-based** to test everything works
2. **Enable LLM** once you're ready for intelligent emotions
3. **Monitor costs** at [OpenAI dashboard](https://platform.openai.com/usage)
4. **Use gpt-4o-mini** for best cost/performance
5. **Keep API key secret** - never commit .env file!

## 🎯 Next Steps

1. **Try it!** Enable LLM and see the difference
2. **Compare** - Watch emotions with LLM vs rule-based
3. **Customize** - Edit system prompt to change personality
4. **Optimize** - Add caching or throttling if needed

## 📚 Resources

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [OpenAI Pricing](https://openai.com/pricing)
- [Get API Key](https://platform.openai.com/api-keys)
- [Check Usage](https://platform.openai.com/usage)

---

**Have fun with intelligent AI Pet emotions! 🤖🎉**


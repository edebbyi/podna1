# Onboarding System Documentation

## 🎯 Why Onboarding is Critical

The onboarding experience is **the most important feature** of Podna because:

1. **It's how we learn everything about the user's aesthetic**
2. It sets initial preferences that seed the RL system
3. It creates the baseline style profile before any portfolio upload
4. It determines the exploration rate (epsilon) and other generation parameters
5. First impressions matter - this is where users fall in love with the product

## 📋 Onboarding Flow (6 Steps)

### Step 1: Basic Information
**Purpose**: Establish identity and context

**Collects**:
- Name
- Email
- Role (Designer, Creative Director, Brand Manager, Student, Other)
- Company (optional)

**Why it matters**: Role influences default features and recommendations

### Step 2: Style Preferences ⭐ CRITICAL
**Purpose**: Seed the initial style understanding

**Collects**:
- **Favorite Brands** (3-5): The Row, Jacquemus, Bottega Veneta, etc.
  - Maps to aesthetic clusters (minimalist luxury, quiet luxury, etc.)
  - Influences initial prompt templates
  
- **Style Descriptors**: Minimalist, Avant-Garde, Classic, Streetwear, etc.
  - Determines primary aesthetic category
  - Weights prompt builder toward these styles
  
- **Color Preferences**: Neutral, Bold, Monochrome, Colorful, etc.
  - Sets default color palette distributions
  - Influences color selection in prompts
  
- **Preferred Silhouettes**: Oversized, Tailored, Fluid, Structured, etc.
  - Guides garment type generation
  - Affects fit and silhouette parameters
  
- **Occasions**: Editorial, Commercial, Runway, Everyday
  - Sets context for generations
  - Influences lighting and styling choices

**Impact on AI**:
```python
# Example: User selects "Minimalist" + "The Row" + "Neutral"
initial_weights = {
    "style.minimalist": 0.8,
    "brand.the_row": 0.7,
    "colors.neutral": 0.9,
    "silhouette.clean": 0.8,
}
```

### Step 3: Design Goals
**Purpose**: Understand how they'll use Podna

**Collects**:
- **Primary Goal**: Inspiration, Client Presentations, Trend Forecasting, Portfolio Building
  - Determines recommended features
  - Affects default generation count and frequency
  
- **Generation Frequency**: Daily, Weekly, Monthly, As Needed
  - Used for notification/email cadence
  - Influences batch generation settings
  
- **Team Size**: Solo, Small Team (2-5), Large Team (6+)
  - Unlocks collaboration features
  - Affects sharing and permission settings

### Step 4: Technical Preferences
**Purpose**: Set generation parameters

**Collects**:
- **Output Styles**: Photorealistic, Editorial, Sketch, Mood Board
  - Sets default rendering style
  - Affects prompt modifiers
  
- **Experimentation Level**: Conservative, Balanced, Experimental ⭐ CRITICAL
  - **Conservative**: epsilon = 0.05 (95% exploitation)
  - **Balanced**: epsilon = 0.10 (90% exploitation)
  - **Experimental**: epsilon = 0.20 (80% exploitation)
  
- **Detail Level**: High, Medium, Low
  - Affects image resolution and refinement iterations

**Impact on RL**:
```python
# Experimentation level directly sets epsilon
if user.experimentation_level == "experimental":
    settings.EPSILON = 0.20  # More exploration
elif user.experimentation_level == "balanced":
    settings.EPSILON = 0.10  # Default
else:  # conservative
    settings.EPSILON = 0.05  # More exploitation
```

### Step 5: Portfolio Upload ⭐ MOST CRITICAL
**Purpose**: Create the baseline style profile

**Requirements**:
- Minimum 10 images (warning)
- Recommended 50+ images (for accuracy)
- Optimal 100+ images (for best results)

**Processing**:
1. Extract images from ZIP or multiple uploads
2. Generate CLIP embeddings for each image
3. Generate Gemini captions describing each image
4. Extract fashion attributes (microdata)
5. Cluster images into style groups
6. Create initial style profile with distributions

**What gets learned**:
- Garment type distribution (41% dresses, 23% blazers, etc.)
- Color palette frequency (navy: 0.35, ivory: 0.28, etc.)
- Fabric preferences (linen: 0.42, silk: 0.31, etc.)
- Silhouette tendencies (a-line: 0.38, tailored: 0.29, etc.)
- Style clusters with signatures

### Step 6: First Generation (Aha Moment!)
**Purpose**: Show immediate value and learn from first feedback

**Process**:
1. Use combined data (onboarding prefs + portfolio analysis)
2. Generate 12 images using exploratory mode
3. Display in gallery
4. User likes/dislikes → immediate learning
5. Show tutorial overlay explaining feedback

**First Prompt Example**:
```
in the signature 'minimalist modern' aesthetic: tailored a-line dress 
with 3/4 sleeves, crafted from cotton-sateen with subtle sheen, 
in navy and ivory palette; embodying clean lines, understated elegance; 
soft directional lighting at 45 degrees, 3/4 front camera angle at 
eye level, clean minimal studio background, modern editorial fashion 
photography style
```

## 🧠 How Onboarding Data Feeds the AI System

### 1. Style Descriptor Agent
```python
# Uses onboarding data to bootstrap style labels
user_style = {
    "primary": "Minimalist Modern",  # From brand + descriptor analysis
    "secondary": ["Classic Elegance", "Quiet Luxury"],
    "confidence": 0.85
}
```

### 2. Trend Analysis Agent
```python
# Combines onboarding prefs with portfolio analysis
initial_distribution = {
    "garments": onboarding.silhouettes,  # Weighted by selection
    "colors": onboarding.color_preferences,
    "styles": onboarding.style_descriptors
}
# Then refined by actual portfolio images
```

### 3. Prompt Builder Agent
```python
# Epsilon set from experimentation level
epsilon = user.generation_settings["epsilon"]

# Initial weights from onboarding
weights = {
    "style.minimalist": 0.8,  # From descriptors
    "brand.the_row": 0.7,     # From favorite brands
    "colors.neutral": 0.9,    # From color prefs
}

# Updated with each feedback event
```

### 4. Feedback Learner Agent
```python
# Baseline expectations set by onboarding
expected_aesthetic = user.style_preferences["style_descriptors"]

# Critiques parsed with context
# "make this more minimal" → boost minimalist weight
# "try something bold" → temporarily increase experimentation
```

## 📊 Data Flow

```
Onboarding Answers
       ↓
User.style_preferences (JSONB)
       ↓
       ├→ Initial Style Profile (clusters, distributions)
       ├→ Generation Settings (epsilon, defaults)
       ├→ Prompt Weights (style, color, silhouette)
       └→ Feature Recommendations
       
Portfolio Upload
       ↓
Image Analysis (embeddings, captions, attributes)
       ↓
       ├→ Refined Style Profile (actual distributions)
       ├→ Style Clusters (K-means on embeddings)
       └→ Updated Prompt Weights
       
Combined Profile
       ↓
First Generation (using both sources)
       ↓
User Feedback (likes, dislikes, critiques)
       ↓
Continuous Learning (RL updates)
```

## 🎨 Example: Complete Onboarding Journey

**User Profile**:
- Name: Sarah Chen
- Role: Creative Director
- Company: Modern Studio

**Style Preferences**:
- Brands: The Row, Lemaire, Jil Sander
- Descriptors: Minimalist, Architectural, Clean
- Colors: Neutral, Monochrome
- Silhouettes: Structured, Tailored
- Experimentation: Balanced (epsilon = 0.10)

**Initial Weights** (before portfolio):
```python
{
    "style.minimalist": 0.85,
    "style.architectural": 0.75,
    "brand.the_row": 0.70,
    "brand.lemaire": 0.65,
    "colors.neutral": 0.90,
    "colors.monochrome": 0.80,
    "silhouette.structured": 0.85,
    "silhouette.tailored": 0.80,
}
```

**After Portfolio Upload** (50 images):
- Actual garment distribution: 45% dresses, 30% blazers, 15% pants, 10% coats
- Color distribution: neutral 65%, black 20%, white 10%, navy 5%
- Fabrics: wool 35%, cotton 30%, linen 20%, silk 15%

**Combined Weights** (used for generation):
```python
{
    "style.minimalist": 0.90,        # Reinforced by portfolio
    "garment.dress": 0.45,           # From actual portfolio
    "garment.blazer": 0.30,
    "colors.neutral": 0.65,          # Refined by actual images
    "fabric.wool": 0.35,             # Learned from portfolio
    "silhouette.structured": 0.82,   # Consistent with prefs
}
```

**First Generation Result**:
12 images that blend:
- Onboarding preferences (minimalist, structured)
- Portfolio learnings (dress-heavy, neutral colors, wool fabrics)
- Slight exploration (epsilon = 0.10 means 1-2 images try variations)

## 🔄 Continuous Improvement

After onboarding, the system continues learning:

1. **Every Like** → Boost weights for attributes in that image
2. **Every Dislike** → Reduce weights for those attributes
3. **Every Critique** → Parse text and adjust specific parameters
4. **Every 10 Feedback Events** → Recompute style profile
5. **Every 50 Feedback Events** → Measure improvement (like rate should increase by 10%+)

## 🎯 Success Metrics

A successful onboarding means:
- User completes all 6 steps ✅
- Uploads 50+ portfolio images ✅
- First generation has 3+ likes (25%+ like rate) ✅
- User submits at least 1 critique ✅
- Returns within 48 hours ✅

## 💡 Best Practices

### For Designers
1. **Show value immediately**: Generate first images right after onboarding
2. **Explain the learning**: Show what Podna learned from their choices
3. **Encourage feedback**: Make likes/dislikes/critiques obvious and easy
4. **Visualize improvement**: Show before/after of how style profile evolves

### For Developers
1. **Save everything**: All onboarding data goes into `user.style_preferences`
2. **Set defaults early**: Use onboarding to set `generation_settings`
3. **Validate inputs**: Ensure quality data (min 3 brands, etc.)
4. **Make it skippable**: Advanced users should be able to skip to portfolio upload
5. **Allow editing**: Users should be able to update preferences anytime

## 🚀 Implementation Checklist

### Backend
- [x] Onboarding API routes (all 6 steps)
- [x] User model with style_preferences and generation_settings
- [ ] Save onboarding data to database
- [ ] Use onboarding data to seed initial style profile
- [ ] Set epsilon based on experimentation level
- [ ] Create initial prompt weights from preferences

### Frontend
- [x] Multi-step onboarding UI (6 steps with progress bar)
- [x] Style preference selection (brands, descriptors, colors)
- [x] Portfolio upload interface
- [ ] First generation trigger
- [ ] Tutorial overlay
- [ ] Preference editing page

### Integration
- [ ] Connect onboarding data to Trend Analysis Agent
- [ ] Use preferences in Prompt Builder Agent
- [ ] Bootstrap initial style profile from onboarding
- [ ] Combine onboarding + portfolio analysis
- [ ] Track onboarding completion rate
- [ ] Measure first-generation success rate

## 📈 Analytics to Track

- Onboarding completion rate (% who finish all 6 steps)
- Average time to complete onboarding
- Drop-off rate by step
- Portfolio upload count (avg images per user)
- First generation like rate
- Time to first critique
- Correlation between experimentation level and satisfaction

---

**Remember**: Onboarding isn't just data collection—it's the foundation of the entire AI system. Every answer shapes how Podna understands and serves the user. Make it delightful! ✨

from typing import Tuple
from app.core.config import get_settings
from app.models.learning import Topic

settings = get_settings()


def _fallback_python_prompt(topic: Topic) -> str:
    return f"""[GEMINI VIDEO PROMPT — PYTHON EDITION: {topic.title}]

1. SCENE & VISUAL STYLE:
- Midnight Aurora dark studio (#101827 background, #7865F5 violet highlights, #35D6C0 teal execution trace).
- Clean developer whiteboard with animated memory frames and JetBrains Mono code overlay.

2. PROBLEM STATEMENT:
- Introduce the real-world engineering and interview problem solved by "{topic.title}".
- Highlight input constraints, expected output, and edge cases (empty input, single element, boundary values).

3. CONCEPT EXPLANATION:
- {topic.introduction}
- Key insight: {topic.explanation[:360].replace(chr(10), " ")}...

4. VISUAL DRY RUN:
- Animate step-by-step state transitions on a concrete 5-element example: [4, 9, 2, 7, 5].
- Highlight pointer/index movement and accumulator updates frame-by-frame.

5. BRUTE-FORCE APPROACH:
- Show the naive nested-loop or unoptimized approach first and animate why it scales poorly on large inputs.

6. OPTIMIZED APPROACH:
- Transition cleanly to the optimal invariant-driven approach.
- Call out why redundant work is eliminated.

7. COMPLETE PYTHON CODE:
```python
{topic.python_code}
```

8. STATEMENT-BY-STATEMENT EXPLANATION:
- Walk through function signature, type hints, boundary guard, core loop invariant, and return dictionary/value.

9. COMPLEXITY ANALYSIS:
- Time Complexity: {topic.time_complexity}
- Space Complexity: {topic.space_complexity}

10. TEST CASES & VERIFICATION:
- Normal case: [4, 9, 2, 7, 5]
- Edge cases: [], [42], negative/duplicate values."""


def _fallback_c_prompt(topic: Topic) -> str:
    return f"""[GEMINI VIDEO PROMPT — C SYSTEMS EDITION: {topic.title}]

1. SCENE & VISUAL STYLE:
- Low-level systems visualization with byte-level stack & heap memory blocks (#101827 canvas, #FFB86B amber address pointers, #35D6C0 active bytes).

2. PROBLEM STATEMENT (SAME CORE PROBLEM IN C):
- Solve "{topic.title}" with explicit memory ownership, zero undefined behavior, and deterministic performance.

3. MEMORY REPRESENTATION:
- Draw stack frames, contiguous array addresses (Base + i * sizeof(type)), and struct alignment/padding if applicable.

4. POINTERS, ARRAYS & STRUCTURES:
- Explain how array decay (`arr` -> `&arr[0]`), pointer dereferencing (`*p`), and `const` correctness work in this implementation.
- Show exact byte offsets and lifetime boundaries (stack vs `malloc`/`free`).

5. COMPLETE C IMPLEMENTATION:
```c
{topic.c_code}
```

6. DIFFERENCES COMPARED WITH PYTHON:
- Python manages object references and automatic garbage collection; C exposes exact memory addresses and fixed-width types.
- Python raises IndexError on out-of-bounds access; C requires explicit `n` bounds parameter and careful index guards.
- Contrast Python's runtime flexibility against C's zero-overhead native execution."""


def _fallback_aiml_prompt(topic: Topic) -> str:
    return f"""[GEMINI VIDEO PROMPT — AI/ML INTUITION & PIPELINE EDITION: {topic.title}]

1. PROBLEM STATEMENT:
- Frame how the principles of "{topic.title}" apply to building reliable ML pipelines (e.g., demand forecasting in GridSense or classification/ranking tasks).

2. MATHEMATICAL INTUITION:
- Visualize objective minimization, vector transformations, or probabilistic tradeoffs underlying the method.
- Formula spotlight: {topic.formulas[0]["expression"] if topic.formulas else "J(w) = DataLoss(w) + lambda * Regularizer(w)"}.

3. DATASET EXPLANATION:
- Show a tabular feature matrix X (rows = samples, columns = engineered features) and target vector y, emphasizing strict train/validation separation to prevent leakage.

4. VISUAL REPRESENTATION:
- Animate feature space separation, gradient descent trajectory on a loss contour, or data-flow DAG.

5. ALGORITHM EXPLANATION:
- Walk through preprocessing, model fitting, loss computation, and regularization/hyperparameter control.

6. PYTHON IMPLEMENTATION:
```python
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
import numpy as np

X = np.random.randn(200, 4)
y = X @ np.array([2.5, -1.3, 0.8, 0.0]) + 0.2 * np.random.randn(200)
X_tr, X_val, y_tr, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
pipe = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
pipe.fit(X_tr, y_tr)
print("Validation R^2:", round(pipe.score(X_val, y_val), 4))
```

7. MODEL TRAINING & EVALUATION:
- Demonstrate cross-validation, RMSE / F1 / ROC-AUC metrics, and residual diagnostics.

8. INTERPRETATION OF RESULTS:
- Explain feature weights, bias-variance balance, and how to diagnose underfitting vs overfitting."""


def generate_video_prompt_text(topic: Topic, prompt_type: str, custom_focus: str = "") -> Tuple[str, str]:
    """
    Generates a structured Gemini video prompt on the backend.
    Uses official google-genai SDK if GEMINI_API_KEY is configured; otherwise falls back cleanly.
    Returns (prompt_text, generated_via).
    """
    if prompt_type == "python":
        base_prompt = _fallback_python_prompt(topic)
    elif prompt_type == "c":
        base_prompt = _fallback_c_prompt(topic)
    else:
        base_prompt = _fallback_aiml_prompt(topic)

    if not settings.GEMINI_API_KEY:
        if custom_focus:
            base_prompt += f"\n\n[CUSTOM FOCUS]: {custom_focus}"
        return base_prompt, "structured_engine"

    try:
        from google import genai

        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        instruction = (
            f"You are an expert educational video director for PrepPilot. "
            f"Generate a detailed, production-ready Gemini video generation prompt for the topic '{topic.title}' "
            f"in mode '{prompt_type.upper()}'. Follow this exact structure and include clean code and complexity:\n\n"
            f"{base_prompt}\n"
        )
        if custom_focus:
            instruction += f"\nAdditional user focus: {custom_focus}\n"

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=instruction,
        )
        text = (response.text or "").strip()
        if text:
            return text, "gemini_api"
    except Exception:
        pass

    return base_prompt, "structured_engine"

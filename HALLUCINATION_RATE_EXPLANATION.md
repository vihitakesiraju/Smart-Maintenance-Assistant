# Hallucination Rate Calculation - Explanation

## Current Implementation

The hallucination rate is calculated as a **proxy metric** based on the assumption that if the LLM provides an answer but there are no source documents retrieved, it's likely hallucinating.

### Formula

```
Hallucination Rate = (Number of queries with answers but no sources / Total queries) × 100%
```

### Code Implementation

Located in `backend/services/metrics_service.py`:

```python
# Hallucination rate: queries with no sources but still answered
no_source_but_answered = sum(
    1 for i in range(len(self.has_answer))
    if self.has_answer[i] and self.source_counts[i] == 0
)
hallucination_rate = (no_source_but_answered / len(self.has_answer) * 100) if self.has_answer else 0.0
```

### How It Works

1. **When a query is processed:**
   - `has_answer`: Boolean indicating if the LLM provided an answer
   - `sources_count`: Number of source documents retrieved (0 if no sources)

2. **Hallucination detection:**
   - If `has_answer = True` AND `sources_count = 0` → Potential hallucination
   - This means the LLM answered without any retrieved context from the knowledge base

3. **Rate calculation:**
   - Count all queries where answer exists but sources = 0
   - Divide by total number of queries
   - Multiply by 100 to get percentage

### Example

If you have 100 queries:
- 95 queries have answers with sources → Not hallucinations
- 3 queries have answers but no sources → Potential hallucinations
- 2 queries have no answers → Not counted

Hallucination Rate = (3 / 100) × 100% = **3%**

## Limitations of Current Approach

### 1. **Proxy Metric, Not True Detection**
- The current method is a **heuristic**, not true hallucination detection
- It assumes: "No sources = Hallucination"
- Reality: LLM might answer correctly from training data, or might hallucinate even with sources

### 2. **False Positives**
- LLM might answer correctly from its training data (not from uploaded manuals)
- This would be flagged as hallucination even though the answer might be correct
- Example: "What is a crusher?" - LLM knows this from training, but no manual sources

### 3. **False Negatives**
- LLM might hallucinate even when sources exist
- Example: Sources mention "replace filter every 100 hours" but LLM says "replace every 50 hours"
- Current method wouldn't catch this

### 4. **No Answer Quality Check**
- Doesn't verify if the answer is factually correct
- Doesn't check if answer contradicts the sources
- Doesn't detect when LLM makes up details not in sources

## More Sophisticated Approaches (Future Improvements)

### 1. **Answer-Source Alignment Check**
```python
def check_answer_alignment(answer, sources):
    # Use embeddings to check if answer aligns with source content
    # Calculate semantic similarity between answer and sources
    # Flag if similarity is too low
```

### 2. **Fact Verification**
```python
def verify_facts(answer, sources):
    # Extract claims from answer
    # Check if claims are supported by sources
    # Flag unsupported claims as potential hallucinations
```

### 3. **Confidence Scoring**
```python
def calculate_confidence(answer, sources, retrieval_scores):
    # Use retrieval scores to determine confidence
    # Low confidence + high answer = potential hallucination
    # High confidence + answer aligned with sources = likely correct
```

### 4. **LLM Self-Evaluation**
```python
def self_evaluate_answer(question, answer, sources):
    # Ask LLM to evaluate its own answer
    # "Does your answer align with the provided sources?"
    # Use LLM's self-assessment as additional signal
```

### 5. **Cross-Validation with Multiple Retrievals**
```python
def cross_validate(answer, multiple_retrieval_results):
    # Retrieve from multiple strategies (different k values, different embeddings)
    # Check if answer is consistent across retrievals
    # Inconsistency might indicate hallucination
```

## Target KPI: <3%

The target is to keep hallucination rate **below 3%**, meaning:
- Out of 100 queries, fewer than 3 should have answers without proper source support
- This ensures high reliability and trust in the system

## Current Mitigation Strategies

1. **Strict Prompt Engineering:**
   ```python
   prompt_template = """...If you don't know the answer based on the context, say so. Don't make up information."""
   ```

2. **Source Verification:**
   - Always retrieve sources (k=5)
   - Only provide answer if sources exist
   - Display sources to users for transparency

3. **Fallback Behavior:**
   - If no sources found, explicitly state: "I couldn't find relevant information"
   - Don't generate answers from training data alone

## Recommendations for Production

1. **Implement Answer-Source Alignment:**
   - Use semantic similarity to verify answer matches sources
   - Flag low-similarity answers as potential hallucinations

2. **Add User Feedback:**
   - Allow users to flag incorrect answers
   - Use feedback to improve detection

3. **Implement Confidence Scores:**
   - Show confidence level with each answer
   - Low confidence = potential hallucination

4. **Regular Auditing:**
   - Manually review flagged cases
   - Refine detection algorithms based on real data

5. **A/B Testing:**
   - Test different prompt strategies
   - Measure impact on hallucination rate

## Summary

The current hallucination rate is a **simple proxy metric** that flags answers without source documents. While useful, it's not perfect. For production, consider implementing more sophisticated detection methods that verify answer quality, alignment with sources, and factual correctness.


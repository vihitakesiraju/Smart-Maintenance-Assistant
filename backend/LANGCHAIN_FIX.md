# LangChain 1.x API Fix

## Problem
The code was using the old LangChain 0.x API (`langchain.chains.RetrievalQA`) which doesn't exist in LangChain 1.x.

## Solution
Updated the RAG service to use the new LangChain 1.x API pattern with:
- `langchain_core.runnables.RunnablePassthrough` for chain composition
- `langchain_core.output_parsers.StrOutputParser` for output parsing
- Runnable pattern with pipe operators (`|`) instead of `RetrievalQA.from_chain_type()`

## Changes Made

1. **Updated imports:**
   - Removed: `from langchain.chains import RetrievalQA`
   - Added: `from langchain_core.runnables import RunnablePassthrough`
   - Added: `from langchain_core.output_parsers import StrOutputParser`

2. **Updated chain creation:**
   - Old: `RetrievalQA.from_chain_type(...)`
   - New: Runnable pattern with `RunnablePassthrough.assign()` and pipe operators

3. **Updated query method:**
   - Old: `self.qa_chain({"query": question})`
   - New: `self.qa_chain.invoke({"question": question})`

## Testing

The backend should now start successfully:
```bash
cd backend
python main.py
```

## Notes

- The functionality remains the same, only the API calls have changed
- All features (RAG, PDF upload, metrics) should work as before
- The new API is more flexible and follows LangChain 1.x best practices


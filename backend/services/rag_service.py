"""
RAG Service - Retrieval Augmented Generation
Handles vector store, embeddings, retrieval, and LLM generation
"""
import os
import asyncio
import uuid
from typing import List, Dict, Optional
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.llms import OpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
import chromadb

class RAGService:
    def __init__(self):
        self.persist_directory = "./chroma_db"
        self.collection_name = os.getenv("CHROMA_COLLECTION", "smart-maintenance")
        self.embeddings = None
        self.llm = None
        self.vector_store = None
        self.qa_chain = None
        self.chroma_client = None
        self.llm_timeout = float(os.getenv("LLM_TIMEOUT_SECONDS", "200"))
        self.allowed_keywords = {
            "maintenance",
            "maintain",
            "repair",
            "troubleshoot",
            "troubleshooting",
            "fault",
            "failure",
            "inspection",
            "lubrication",
            "bearing",
            "crusher",
            "screen",
            "equipment",
            "temperature",
            "vibration",
            "manual",
            "safety",
            "procedure",
            "shutdown",
            "startup",
            "sensor",
            "motor",
            "pressure",
            "gear",
            "alignment",
            "methods"
        }
        self.disallowed_phrases = {
            "what are you doing",
            "how are you",
            "tell me a joke",
            "who are you",
            "what is your name",
            "how old are you",
            "sing a song",
            "what's up",
        }
        # Only use an API key if explicitly provided; fall back to local pipelines otherwise
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        
        # Configure Chroma Cloud client if credentials are provided
        chroma_api_key = os.getenv("CHROMA_API_KEY")
        chroma_tenant = os.getenv("CHROMA_TENANT")
        chroma_database = os.getenv("CHROMA_DATABASE")

        if chroma_api_key and chroma_tenant and chroma_database:
            try:
                self.chroma_client = chromadb.CloudClient(
                    api_key=chroma_api_key,
                    tenant=chroma_tenant,
                    database=chroma_database
                )
                print(f"Connected to Chroma Cloud database '{chroma_database}'.")
            except Exception as exc:
                self.chroma_client = None
                print("Warning: Could not initialize Chroma Cloud client. Falling back to local Chroma instance.")
                print(f"Chroma Cloud error: {exc}")
        else:
            self.chroma_client = None
        
        # Initialize with default model if no API key
        if not self.openai_api_key:
            print("Warning: OPENAI_API_KEY not set. Using default embeddings.")
            # Fallback to sentence transformers for local use
            try:
                self.embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2"
                )
            except Exception as exc:
                print("Please install sentence-transformers or set OPENAI_API_KEY")
                print(f"HuggingFaceEmbeddings initialization error: {exc}")
    
    async def initialize(self):
        """Initialize embeddings, LLM, and vector store"""
        # Initialize embeddings
        if not self.embeddings:
            if self.openai_api_key:
                self.embeddings = OpenAIEmbeddings(openai_api_key=self.openai_api_key)
            else:
                self.embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2"
                )
        
        # Initialize LLM
        if self.openai_api_key:
            try:
                # Use ChatOpenAI (newer API)
                self.llm = ChatOpenAI(
                    temperature=0.1,
                    openai_api_key=self.openai_api_key,
                    model_name="gpt-3.5-turbo"
                )
            except Exception as e:
                print(f"Error initializing OpenAI LLM: {e}")
                # Fallback to regular OpenAI
                try:
                    self.llm = OpenAI(
                        temperature=0.1,
                        openai_api_key=self.openai_api_key
                    )
                except:
                    print("Could not initialize OpenAI LLM. Using fallback.")
                    self.llm = None
        else:
            # Fallback: Try to use a local LLM or provide a simple response
            print("Warning: OPENAI_API_KEY not set. Using fallback mode.")
            print("For production use, please set OPENAI_API_KEY or configure a local LLM.")
            # Create a simple mock LLM for demonstration
            try:
                # Try Ollama if available
                from langchain_ollama import OllamaLLM
                ollama_model = os.getenv("OLLAMA_MODEL", "llama2")
                candidate_llm = OllamaLLM(
                    model=ollama_model,
                    temperature=0.1,
                    num_ctx=int(os.getenv("OLLAMA_NUM_CTX", "2048")),
                    num_predict=int(os.getenv("OLLAMA_NUM_PREDICT", "256"))
                )
                # Perform a lightweight health check to confirm Ollama is reachable
                try:
                    candidate_llm.invoke("ping")
                    self.llm = candidate_llm
                    print(f"Using Ollama with {ollama_model} model")
                except Exception as ollama_connection_error:
                    raise RuntimeError(f"Ollama is not reachable: {ollama_connection_error}") from ollama_connection_error
            except Exception as ollama_error:
                # Last resort: create a simple wrapper
                self.llm = self._create_simple_llm()
                print(f"Using simple fallback LLM. Set OPENAI_API_KEY for full functionality. Ollama error: {ollama_error}")
        
        # Initialize or load vector store
        try:
            if self.chroma_client:
                self.vector_store = Chroma(
                    client=self.chroma_client,
                    collection_name=self.collection_name,
                    embedding_function=self.embeddings
                )
                print(f"Connected to Chroma Cloud collection '{self.collection_name}'.")
            else:
                self.vector_store = Chroma(
                    persist_directory=self.persist_directory,
                    collection_name=self.collection_name,
                    embedding_function=self.embeddings
                )
                print(f"Loaded existing vector store from {self.persist_directory}")
        except Exception as vector_error:
            print(f"Error initializing vector store: {vector_error}")
            if self.chroma_client:
                print("Falling back to local Chroma instance.")
                self.chroma_client = None
                self.vector_store = Chroma(
                    persist_directory=self.persist_directory,
                    collection_name=self.collection_name,
                    embedding_function=self.embeddings
                )
                print(f"Loaded local vector store from {self.persist_directory}")
            else:
                self.vector_store = Chroma(
                    persist_directory=self.persist_directory,
                    collection_name=self.collection_name,
                    embedding_function=self.embeddings
                )
                print(f"Created new vector store at {self.persist_directory}")
        
        # Create QA chain with custom prompt
        prompt_template = """You are a helpful assistant for crusher unit maintenance. 
Use the following pieces of context from maintenance manuals to answer the question. 
If you don't know the answer based on the context, say so. Don't make up information.

Context: {context}

Question: {question}

Provide a detailed, accurate answer based only on the context provided:"""
        
        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )
        
        try:
            # Create retriever
            self.retriever = self.vector_store.as_retriever(
                search_kwargs={"k": 5}  # Top 5 most relevant chunks
            )
            
            # Create QA chain using LangChain 1.x pattern
            def format_docs(docs):
                return "\n\n".join(doc.page_content for doc in docs)
            
            # Create the chain using Runnable pattern
            retrieval_chain = (
                RunnablePassthrough.assign(
                    context=lambda x: format_docs(self.retriever.invoke(x["question"]))
                )
                | PROMPT
                | self.llm
                | StrOutputParser()
            )
            
            self.qa_chain = retrieval_chain
            self.qa_prompt = PROMPT
        except Exception as e:
            print(f"Error creating QA chain: {e}")
            # Create a simpler version
            self.qa_chain = None
            self.retriever = self.vector_store.as_retriever(search_kwargs={"k": 5})
            self.qa_prompt = PROMPT
    
    async def add_documents(self, documents: List[Document], source_name: str):
        """Add documents to vector store"""
        if not self.vector_store:
            await self.initialize()
        
        # Add documents to vector store
        self.vector_store.add_documents(documents)
        try:
            self.vector_store.persist()
        except Exception as persist_error:
            print(f"Persist warning (ignored): {persist_error}")
        
        print(f"Added {len(documents)} chunks from {source_name} to vector store")
    
    async def query(self, question: str, conversation_id: Optional[str] = None) -> Dict:
        """
        Query the RAG system
        Returns answer, sources, and conversation_id
        """
        if not self.qa_chain:
            await self.initialize()
        
        if conversation_id is None:
            conversation_id = str(uuid.uuid4())
        
        if not self._is_domain_question(question):
            return {
                "answer": "That's outside my scope. Please ask about equipment troubleshooting or maintenance.",
                "sources": [],
                "conversation_id": conversation_id,
            }
        
        # Get answer from QA chain
        try:
            if self.qa_chain:
                # Use the chain with the new LangChain 1.x API
                answer = await asyncio.wait_for(
                    asyncio.to_thread(self.qa_chain.invoke, {"question": question}),
                    timeout=self.llm_timeout
                )
                
                # Get sources from retrieved documents
                docs = await asyncio.to_thread(self.retriever.invoke, question)
                if not docs or all(not doc.page_content.strip() for doc in docs):
                    return {
                        "answer": "That's outside my scope. Please ask about equipment troubleshooting or maintenance.",
                        "sources": [],
                        "conversation_id": conversation_id,
                    }

                sources = []
                for doc in docs:
                    source_name = doc.metadata.get("source", "Unknown")
                    if source_name not in sources:
                        sources.append(source_name)
                
                final_answer = (
                    answer.strip()
                    if answer and answer.strip()
                    else "I cannot answer this question at this time."
                )
                
                if final_answer == "I cannot answer this question at this time.":
                    sources = []
                
                return {
                    "answer": final_answer,
                    "sources": sources,
                    "conversation_id": conversation_id
                }
            else:
                # Fallback: simple retrieval without LLM
                docs = await asyncio.to_thread(self.retriever.invoke, question)
                if not docs or all(not doc.page_content.strip() for doc in docs):
                    return {
                        "answer": "That's outside my scope. Please ask about equipment troubleshooting or maintenance.",
                        "sources": [],
                        "conversation_id": conversation_id,
                    }
                sources = []
                context = ""
                for doc in docs:
                    source_name = doc.metadata.get("source", "Unknown")
                    if source_name not in sources:
                        sources.append(source_name)
                    context += doc.page_content + "\n\n"
                
                # Simple answer based on retrieved context
                if context:
                    answer = f"Based on the maintenance manuals, here's what I found:\n\n{context[:]}..."
                    return {
                        "answer": answer,
                        "sources": sources,
                        "conversation_id": conversation_id
                    }
                else:
                    return {
                        "answer": "That's outside my scope. Please ask about equipment troubleshooting or maintenance.",
                        "sources": [],
                        "conversation_id": conversation_id
                    }
                
        except asyncio.TimeoutError:
            docs = await asyncio.to_thread(self.retriever.invoke, question)
            if not docs or all(not doc.page_content.strip() for doc in docs):
                return {
                    "answer": "That's outside my scope. Please ask about equipment troubleshooting or maintenance.",
                    "sources": [],
                    "conversation_id": conversation_id,
                }
            sources = []
            for doc in docs:
                source_name = doc.metadata.get("source", "Unknown")
                if source_name not in sources:
                    sources.append(source_name)
            answer = self._basic_retrieval_summary(question, docs)
            return {
                "answer": answer,
                "sources": sources,
                "conversation_id": conversation_id
            }
        except Exception as e:
            print(f"Error in query: {e}")
            error_message = str(e)
            if "insufficient_quota" in error_message or "You exceeded your current quota" in error_message:
                return self._quota_exceeded_fallback(question, conversation_id)
            return {
                "answer": f"I encountered an error processing your question: {error_message}. Please try again or check your configuration.",
                "sources": [],
                "conversation_id": conversation_id
            }
    
    async def list_uploaded_files(self) -> List[Dict]:
        """List all uploaded files (sources) in the vector store"""
        if not self.vector_store:
            await self.initialize()
        
        try:
            # Get all documents from the vector store
            # Note: ChromaDB doesn't have a direct way to list unique sources
            # We'll need to query and extract unique sources
            # For now, return empty list if vector store is empty
            collection = self.vector_store._collection
            if collection is None:
                return []
            
            # Get all documents metadata
            results = collection.get()
            if not results or 'metadatas' not in results:
                return []
            
            # Extract unique sources
            sources = {}
            metadatas = results.get('metadatas', [])
            ids = results.get('ids', [])
            
            for i, metadata in enumerate(metadatas):
                if metadata and 'source' in metadata:
                    source_name = metadata['source']
                    if source_name not in sources:
                        # Count chunks for this source
                        chunk_count = sum(1 for m in metadatas if m and m.get('source') == source_name)
                        sources[source_name] = {
                            'filename': source_name,
                            'chunks': chunk_count,
                            'id': ids[i] if i < len(ids) else None
                        }
            
            return list(sources.values())
        except Exception as e:
            print(f"Error listing files: {e}")
            return []
    
    async def delete_file(self, filename: str) -> bool:
        """Delete all documents for a specific file from the vector store"""
        if not self.vector_store:
            await self.initialize()
        
        try:
            collection = self.vector_store._collection
            if collection is None:
                return False
            
            # Get all documents
            results = collection.get()
            if not results or 'metadatas' not in results:
                return False
            
            # Find IDs of documents with matching source
            ids_to_delete = []
            metadatas = results.get('metadatas', [])
            ids = results.get('ids', [])
            
            for i, metadata in enumerate(metadatas):
                if metadata and metadata.get('source') == filename:
                    if i < len(ids):
                        ids_to_delete.append(ids[i])
            
            if ids_to_delete:
                # Delete documents by IDs
                collection.delete(ids=ids_to_delete)
                try:
                    self.vector_store.persist()
                except Exception as persist_error:
                    print(f"Persist warning (ignored): {persist_error}")
                
                # remove the physical file if it still exists in uploads
                uploads_path = os.path.join("uploads", filename)
                if os.path.exists(uploads_path):
                    try:
                        os.remove(uploads_path)
                        print(f"Removed file from uploads directory: {uploads_path}")
                    except Exception as file_error:
                        print(f"Warning: unable to remove file '{uploads_path}': {file_error}")
                
                # Rebuild the retriever so it reflects the latest collection state
                self.retriever = self.vector_store.as_retriever(search_kwargs={"k": 5})
                print(f"Deleted {len(ids_to_delete)} chunks for {filename}")
                return True
            
            return False
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False
    
    async def reset(self):
        """Reset the vector store"""
        import shutil
        if self.chroma_client and self.vector_store:
            try:
                self.vector_store._collection.delete()
                print(f"Cleared Chroma Cloud collection '{self.collection_name}'.")
            except Exception as cloud_reset_error:
                print(f"Warning: unable to reset Chroma Cloud collection: {cloud_reset_error}")
        else:
            if os.path.exists(self.persist_directory):
                shutil.rmtree(self.persist_directory)
        await self.initialize()

    def _quota_exceeded_fallback(self, question: str, conversation_id: str) -> Dict:
        """
        Provide a graceful fallback response when the OpenAI quota is exhausted.
        """
        docs = []
        sources = []
        try:
            docs = self.retriever.invoke(question)
            for doc in docs:
                source_name = doc.metadata.get("source", "Unknown")
                if source_name not in sources:
                    sources.append(source_name)
        except Exception as retrieval_error:
            print(f"Fallback retrieval error: {retrieval_error}")

        if docs:
            context = "\n\n".join(doc.page_content[:100] for doc in docs)
            answer = (
                "I can't reach the language model because the OpenAI API quota has been exceeded. "
                "Here is the most relevant information retrieved from your manuals:\n\n"
                f"{context}\n\n"
                "To restore full responses, provide a valid OPENAI_API_KEY with available usage or configure a local LLM."
            )
        else:
            answer = (
                "I can't reach the language model because the OpenAI API quota has been exceeded, "
                "and I couldn't retrieve any relevant content to share. "
                "Please provide a valid OPENAI_API_KEY with available usage or configure a local LLM."
            )

        return {
            "answer": answer,
            "sources": sources,
            "conversation_id": conversation_id
        }

    def _create_simple_llm(self):
        class SimpleLLM:
            def __init__(self):
                self.default_response = (
                    "Please set OPENAI_API_KEY environment variable (or configure a local LLM) "
                    "to enable full answer generation. For now, I can only provide basic responses "
                    "based on document retrieval."
                )

            def __call__(self, prompt):
                return self.default_response

            def invoke(self, prompt, **kwargs):
                return self.default_response

        return SimpleLLM()

    def _is_domain_question(self, question: str) -> bool:
        normalized = question.lower().strip()
        if not normalized:
            return False
        if any(phrase in normalized for phrase in self.disallowed_phrases):
            return False
        if any(keyword in normalized for keyword in self.allowed_keywords):
            return True
        return False

    def _basic_retrieval_summary(self, question: str, docs: List[Document]) -> str:
        if not docs:
            return (
                "That's outside my scope. Please ask about equipment troubleshooting or maintenance."
            )
        summary_sections = []
        for doc in docs[:3]:
            snippet = doc.page_content.strip()
            if len(snippet) > 450:
                snippet = snippet[:450].rsplit(" ", 1)[0] + "..."
            summary_sections.append(f"- {snippet}")
        return (
            "The language model took too long to respond, so here are the most relevant excerpts I found:\n\n"
            + "\n\n".join(summary_sections)
        )


"""
RAG Service - Retrieval Augmented Generation
Handles vector store, embeddings, retrieval, and LLM generation
"""
import os
import uuid
from typing import List, Dict, Optional
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.llms import OpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.documents import Document
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
import chromadb
from chromadb.config import Settings

class RAGService:
    def __init__(self):
        self.embeddings = None
        self.llm = None
        self.vector_store = None
        self.qa_chain = None
        self.persist_directory = "./chroma_db"
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        
        # Initialize with default model if no API key
        if not self.openai_api_key:
            print("Warning: OPENAI_API_KEY not set. Using default embeddings.")
            # Fallback to sentence transformers for local use
            try:
                from langchain.embeddings import HuggingFaceEmbeddings
                self.embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2"
                )
            except:
                print("Please install sentence-transformers or set OPENAI_API_KEY")
    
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
                from langchain_community.llms import Ollama
                self.llm = Ollama(model="llama2", temperature=0.1)
                print("Using Ollama with llama2 model")
            except:
                # Last resort: create a simple wrapper
                class SimpleLLM:
                    def __call__(self, prompt):
                        return "Please set OPENAI_API_KEY environment variable to use the full RAG capabilities. For now, I can only provide basic responses based on document retrieval."
                self.llm = SimpleLLM()
                print("Using simple fallback LLM. Set OPENAI_API_KEY for full functionality.")
        
        # Initialize or load vector store
        try:
            self.vector_store = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings
            )
            print(f"Loaded existing vector store from {self.persist_directory}")
        except:
            # Create new vector store
            self.vector_store = Chroma(
                persist_directory=self.persist_directory,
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
        self.vector_store.persist()
        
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
        
        # Get answer from QA chain
        try:
            if self.qa_chain:
                # Use the chain with the new LangChain 1.x API
                answer = self.qa_chain.invoke({"question": question})
                
                # Get sources from retrieved documents
                docs = self.retriever.invoke(question)
                sources = []
                for doc in docs:
                    source_name = doc.metadata.get("source", "Unknown")
                    if source_name not in sources:
                        sources.append(source_name)
                
                return {
                    "answer": answer if answer else "I couldn't find an answer to your question.",
                    "sources": sources,
                    "conversation_id": conversation_id
                }
            else:
                # Fallback: simple retrieval without LLM
                docs = self.retriever.invoke(question)
                sources = []
                context = ""
                for doc in docs:
                    source_name = doc.metadata.get("source", "Unknown")
                    if source_name not in sources:
                        sources.append(source_name)
                    context += doc.page_content + "\n\n"
                
                # Simple answer based on retrieved context
                if context:
                    answer = f"Based on the maintenance manuals, here's what I found:\n\n{context[:500]}..."
                else:
                    answer = "I couldn't find relevant information in the maintenance manuals for your question."
                
                return {
                    "answer": answer,
                    "sources": sources,
                    "conversation_id": conversation_id
                }
        except Exception as e:
            print(f"Error in query: {e}")
            return {
                "answer": f"I encountered an error processing your question: {str(e)}. Please try again or check your configuration.",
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
                self.vector_store.persist()
                print(f"Deleted {len(ids_to_delete)} chunks for {filename}")
                return True
            
            return False
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False
    
    async def reset(self):
        """Reset the vector store"""
        import shutil
        if os.path.exists(self.persist_directory):
            shutil.rmtree(self.persist_directory)
        await self.initialize()


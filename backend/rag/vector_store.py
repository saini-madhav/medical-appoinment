"""
Vector store for FAQ documents using ChromaDB
"""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import os
import json
from .embeddings import EmbeddingModel


class VectorStore:
    """Manages vector storage and retrieval for FAQ system"""
    
    def __init__(self, persist_directory: str = "./data/vectordb"):
        """
        Initialize vector store
        
        Args:
            persist_directory: Directory to persist the vector database
        """
        self.persist_directory = persist_directory
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Initialize embedding model
        self.embedding_model = EmbeddingModel()
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="clinic_faq",
            metadata={"description": "Clinic FAQ and information"}
        )
    
    def add_documents(self, documents: List[str], metadatas: List[Dict], ids: List[str]):
        """
        Add documents to the vector store
        
        Args:
            documents: List of document texts
            metadatas: List of metadata dicts for each document
            ids: List of unique IDs for each document
        """
        # Generate embeddings
        embeddings = self.embedding_model.encode(documents)
        
        # Add to collection
        self.collection.add(
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas,
            ids=ids
        )
    
    def query(self, query_text: str, top_k: int = 3) -> Dict:
        """
        Query the vector store for similar documents
        
        Args:
            query_text: Query string
            top_k: Number of top results to return
            
        Returns:
            Dictionary with documents, distances, and metadatas
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode_single(query_text)
        
        # Query collection
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )
        
        return {
            "documents": results["documents"][0] if results["documents"] else [],
            "distances": results["distances"][0] if results["distances"] else [],
            "metadatas": results["metadatas"][0] if results["metadatas"] else []
        }
    
    def clear(self):
        """Clear all documents from the collection"""
        self.client.delete_collection("clinic_faq")
        self.collection = self.client.get_or_create_collection(
            name="clinic_faq",
            metadata={"description": "Clinic FAQ and information"}
        )
    
    def get_count(self) -> int:
        """Get the number of documents in the collection"""
        return self.collection.count()

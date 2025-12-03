"""
RAG system for FAQ retrieval and answering
"""
import json
import os
from typing import List, Dict
from .vector_store import VectorStore


class FAQRAG:
    """Retrieval Augmented Generation for FAQ system"""
    
    def __init__(self, clinic_info_path: str = "./data/clinic_info.json"):
        """
        Initialize FAQ RAG system
        
        Args:
            clinic_info_path: Path to clinic information JSON file
        """
        self.vector_store = VectorStore()
        self.clinic_info_path = clinic_info_path
        
        # Load and index clinic information if not already done
        if self.vector_store.get_count() == 0:
            self._index_clinic_information()
    
    def _index_clinic_information(self):
        """Index clinic information into vector store"""
        with open(self.clinic_info_path, 'r') as f:
            clinic_data = json.load(f)
        
        documents = []
        metadatas = []
        ids = []
        
        # Index clinic details
        clinic_details = clinic_data.get("clinic_details", {})
        
        # Location and directions
        doc = f"Clinic Location: {clinic_details.get('name')} is located at {clinic_details.get('location')}. Directions: {clinic_details.get('directions')}"
        documents.append(doc)
        metadatas.append({"category": "location", "type": "info"})
        ids.append("location_1")
        
        # Parking information
        doc = f"Parking Information: {clinic_details.get('parking')}"
        documents.append(doc)
        metadatas.append({"category": "parking", "type": "info"})
        ids.append("parking_1")
        
        # Hours of operation
        hours = clinic_details.get('hours_of_operation', {})
        hours_text = "Clinic Hours of Operation: " + ", ".join([f"{day.capitalize()}: {time}" for day, time in hours.items()])
        documents.append(hours_text)
        metadatas.append({"category": "hours", "type": "info"})
        ids.append("hours_1")
        
        # Insurance and billing
        insurance_data = clinic_data.get("insurance_billing", {})
        
        doc = f"Accepted Insurance: We accept {', '.join(insurance_data.get('accepted_insurance', []))}."
        documents.append(doc)
        metadatas.append({"category": "insurance", "type": "info"})
        ids.append("insurance_1")
        
        doc = f"Payment Methods: {', '.join(insurance_data.get('payment_methods', []))}."
        documents.append(doc)
        metadatas.append({"category": "payment", "type": "info"})
        ids.append("payment_1")
        
        doc = f"Billing Policies: {insurance_data.get('billing_policies')}"
        documents.append(doc)
        metadatas.append({"category": "billing", "type": "policy"})
        ids.append("billing_1")
        
        # Visit preparation
        visit_prep = clinic_data.get("visit_preparation", {})
        
        doc = f"Required Documents for Visit: {', '.join(visit_prep.get('required_documents', []))}"
        documents.append(doc)
        metadatas.append({"category": "visit_preparation", "type": "info"})
        ids.append("documents_1")
        
        doc = f"First Visit Procedures: {visit_prep.get('first_visit_procedures')}"
        documents.append(doc)
        metadatas.append({"category": "visit_preparation", "type": "procedure"})
        ids.append("first_visit_1")
        
        doc = f"What to Bring: {', '.join(visit_prep.get('what_to_bring', []))}"
        documents.append(doc)
        metadatas.append({"category": "visit_preparation", "type": "info"})
        ids.append("bring_1")
        
        # Policies
        policies = clinic_data.get("policies", {})
        
        doc = f"Cancellation Policy: {policies.get('cancellation_policy')}"
        documents.append(doc)
        metadatas.append({"category": "policy", "type": "cancellation"})
        ids.append("cancellation_1")
        
        doc = f"Late Arrival Policy: {policies.get('late_arrival_policy')}"
        documents.append(doc)
        metadatas.append({"category": "policy", "type": "late_arrival"})
        ids.append("late_arrival_1")
        
        doc = f"COVID-19 Protocols: {policies.get('covid19_protocols')}"
        documents.append(doc)
        metadatas.append({"category": "policy", "type": "covid19"})
        ids.append("covid_1")
        
        # Appointment types
        apt_types = clinic_data.get("appointment_types", {})
        for apt_type, details in apt_types.items():
            doc = f"{apt_type.replace('_', ' ').title()}: {details.get('description')}. Duration: {details.get('duration')} minutes. Price: {details.get('price_range')}"
            documents.append(doc)
            metadatas.append({"category": "appointment_type", "type": apt_type})
            ids.append(f"apt_type_{apt_type}")
        
        # Contact information
        contact = clinic_data.get("contact", {})
        doc = f"Contact Information - Phone: {contact.get('phone')}, Email: {contact.get('email')}, Website: {contact.get('website')}, Emergency Line: {contact.get('emergency_line')}"
        documents.append(doc)
        metadatas.append({"category": "contact", "type": "info"})
        ids.append("contact_1")
        
        # Add all documents to vector store
        self.vector_store.add_documents(documents, metadatas, ids)
        
        print(f"Indexed {len(documents)} FAQ documents")
    
    def retrieve_relevant_info(self, query: str, top_k: int = 3) -> Dict:
        """
        Retrieve relevant information for a query
        
        Args:
            query: User's question
            top_k: Number of relevant documents to retrieve
            
        Returns:
            Dictionary with retrieved documents and metadata
        """
        results = self.vector_store.query(query, top_k=top_k)
        
        return {
            "query": query,
            "relevant_info": [
                {
                    "content": doc,
                    "category": meta.get("category"),
                    "relevance_score": 1 - dist  # Convert distance to similarity score
                }
                for doc, meta, dist in zip(
                    results["documents"],
                    results["metadatas"],
                    results["distances"]
                )
            ]
        }
    
    def answer_faq(self, query: str, top_k: int = 3) -> Dict:
        """
        Answer a FAQ query using retrieved information
        
        Args:
            query: User's question
            top_k: Number of relevant documents to consider
            
        Returns:
            Dictionary with answer and source information
        """
        retrieved = self.retrieve_relevant_info(query, top_k)
        
        # Format answer from retrieved information
        answer_parts = []
        for info in retrieved["relevant_info"]:
            if info["relevance_score"] > 0.3:  # Only include relevant results
                answer_parts.append(info["content"])
        
        answer = "\n\n".join(answer_parts) if answer_parts else "I don't have specific information about that. Please call our office at (555) 123-4567 for more details."
        
        return {
            "query": query,
            "answer": answer,
            "sources": retrieved["relevant_info"],
            "confidence": max([info["relevance_score"] for info in retrieved["relevant_info"]]) if retrieved["relevant_info"] else 0
        }

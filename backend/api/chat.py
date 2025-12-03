"""
Chat API endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Dict
from ..models.schemas import ChatMessage, ChatResponse, FAQQuery, FAQResponse
from ..agent.scheduling_agent import SchedulingAgent
from ..rag.faq_rag import FAQRAG

router = APIRouter()

# Initialize agent and RAG system
scheduling_agent = SchedulingAgent()
faq_rag = FAQRAG()


@router.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage) -> ChatResponse:
    """
    Main chat endpoint for conversational scheduling
    
    Args:
        message: User's chat message
        
    Returns:
        Agent's response
    """
    try:
        response = scheduling_agent.process_message(message)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")


@router.post("/faq", response_model=FAQResponse)
async def query_faq(query: FAQQuery) -> FAQResponse:
    """
    Direct FAQ query endpoint
    
    Args:
        query: User's FAQ question
        
    Returns:
        FAQ answer with sources
    """
    try:
        result = faq_rag.answer_faq(query.query, top_k=query.top_k)
        
        return FAQResponse(
            query=query.query,
            answers=[info for info in result["sources"]],
            relevance_scores=[info["relevance_score"] for info in result["sources"]]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error querying FAQ: {str(e)}")


@router.get("/conversation/{conversation_id}")
async def get_conversation(conversation_id: str) -> Dict:
    """
    Get conversation history and state
    
    Args:
        conversation_id: ID of the conversation
        
    Returns:
        Conversation details
    """
    try:
        if conversation_id not in scheduling_agent.conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        conversation = scheduling_agent.conversations[conversation_id]
        
        return {
            "conversation_id": conversation_id,
            "phase": conversation.phase,
            "messages_history": conversation.messages_history,
            "collected_info": conversation.collected_info,
            "appointment_preferences": conversation.appointment_preferences,
            "created_at": conversation.created_at.isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching conversation: {str(e)}")


@router.delete("/conversation/{conversation_id}")
async def delete_conversation(conversation_id: str) -> Dict:
    """
    Delete/reset a conversation
    
    Args:
        conversation_id: ID of the conversation to delete
        
    Returns:
        Confirmation message
    """
    try:
        if conversation_id in scheduling_agent.conversations:
            del scheduling_agent.conversations[conversation_id]
            return {"message": "Conversation deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Conversation not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting conversation: {str(e)}")


@router.get("/health")
async def health_check() -> Dict:
    """Health check endpoint"""
    return {
        "status": "healthy",
        "agent": "ready",
        "rag_documents": faq_rag.vector_store.get_count()
    }

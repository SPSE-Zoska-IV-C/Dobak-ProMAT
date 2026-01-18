"""
RAG Service Module
Provides document processing, embedding, and chat functionality using Ollama
"""

import os
import re
import json
import hashlib
import struct
import sqlite3
from typing import List, Tuple, Optional, Dict, Any

import requests
import numpy as np
from PyPDF2 import PdfReader
from docx import Document

# Ollama configuration
OLLAMA_BASE_URL = os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434')
EMBEDDING_MODEL = os.environ.get('OLLAMA_EMBEDDING_MODEL', 'nomic-embed-text')
CHAT_MODEL = os.environ.get('OLLAMA_CHAT_MODEL', 'gemma3:4b')

# Chunking configuration
CHUNK_SIZE = 500  # characters
CHUNK_OVERLAP = 100  # characters


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text content from a PDF file.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text as a string
    """
    try:
        reader = PdfReader(file_path)
        text_parts = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
        return '\n'.join(text_parts)
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text content from a DOCX file.
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        Extracted text as a string
    """
    try:
        doc = Document(file_path)
        text_parts = []
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        return '\n'.join(text_parts)
    except Exception as e:
        raise Exception(f"Failed to extract text from DOCX: {str(e)}")


def extract_text(file_path: str, mime_type: str) -> str:
    """
    Extract text from a document based on its MIME type.
    
    Args:
        file_path: Path to the file
        mime_type: MIME type of the file
        
    Returns:
        Extracted text as a string
    """
    if mime_type == 'application/pdf' or file_path.lower().endswith('.pdf'):
        return extract_text_from_pdf(file_path)
    elif mime_type in ['application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                       'application/msword'] or file_path.lower().endswith('.docx'):
        return extract_text_from_docx(file_path)
    else:
        # Try to read as plain text
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except:
            raise Exception(f"Unsupported file type: {mime_type}")


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[Dict[str, Any]]:
    """
    Split text into overlapping chunks for embedding.
    
    Args:
        text: The text to chunk
        chunk_size: Maximum size of each chunk in characters
        overlap: Number of overlapping characters between chunks
        
    Returns:
        List of dicts with 'content', 'char_start', 'char_end' keys
    """
    if not text or not text.strip():
        return []
    
    # Clean the text
    text = re.sub(r'\s+', ' ', text).strip()
    
    chunks = []
    start = 0
    chunk_index = 0
    
    while start < len(text):
        end = min(start + chunk_size, len(text))
        
        # Try to end at a sentence boundary if possible
        if end < len(text):
            # Look for sentence endings
            for sep in ['. ', '! ', '? ', '\n']:
                last_sep = text[start:end].rfind(sep)
                if last_sep > chunk_size // 2:  # At least half the chunk
                    end = start + last_sep + len(sep)
                    break
        
        chunk_content = text[start:end].strip()
        
        if chunk_content:
            chunks.append({
                'chunk_index': chunk_index,
                'content': chunk_content,
                'char_start': start,
                'char_end': end
            })
            chunk_index += 1
        
        # Move start position with overlap
        start = end - overlap if end < len(text) else end
    
    return chunks


def generate_embedding(text: str) -> Optional[List[float]]:
    """
    Generate embedding for text using Ollama.
    
    Args:
        text: Text to embed
        
    Returns:
        List of floats representing the embedding, or None on failure
    """
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/embeddings",
            json={
                "model": EMBEDDING_MODEL,
                "prompt": text
            },
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        return data.get('embedding')
    except requests.exceptions.RequestException as e:
        print(f"Embedding generation failed: {e}")
        return None


def embedding_to_bytes(embedding: List[float]) -> bytes:
    """Convert embedding list to bytes for storage."""
    return struct.pack(f'{len(embedding)}f', *embedding)


def bytes_to_embedding(data: bytes) -> List[float]:
    """Convert stored bytes back to embedding list."""
    num_floats = len(data) // 4
    return list(struct.unpack(f'{num_floats}f', data))


def cosine_similarity(a: List[float], b: List[float]) -> float:
    """
    Calculate cosine similarity between two embeddings.
    
    Args:
        a: First embedding
        b: Second embedding
        
    Returns:
        Cosine similarity score between 0 and 1
    """
    a = np.array(a)
    b = np.array(b)
    
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    
    if norm_a == 0 or norm_b == 0:
        return 0.0
    
    return float(np.dot(a, b) / (norm_a * norm_b))


def search_similar_chunks(
    db: sqlite3.Connection,
    query_embedding: List[float],
    project_id: int,
    top_k: int = 5
) -> List[Dict[str, Any]]:
    """
    Find the most similar chunks to a query embedding.
    
    Args:
        db: Database connection
        query_embedding: The query embedding
        project_id: Project ID to search within
        top_k: Number of results to return
        
    Returns:
        List of chunk dicts with similarity scores
    """
    # Get all embeddings for this project
    results = db.execute('''
        SELECT c.id, c.document_id, c.content, c.chunk_index,
               c.char_start, c.char_end, e.embedding,
               d.original_filename
        FROM chunks c
        JOIN embeddings e ON c.id = e.chunk_id
        JOIN documents d ON c.document_id = d.id
        WHERE d.project_id = ?
    ''', (project_id,)).fetchall()
    
    if not results:
        return []
    
    # Calculate similarities
    scored_chunks = []
    for row in results:
        chunk_embedding = bytes_to_embedding(row['embedding'])
        similarity = cosine_similarity(query_embedding, chunk_embedding)
        
        scored_chunks.append({
            'chunk_id': row['id'],
            'document_id': row['document_id'],
            'document_name': row['original_filename'],
            'content': row['content'],
            'chunk_index': row['chunk_index'],
            'char_start': row['char_start'],
            'char_end': row['char_end'],
            'similarity': similarity
        })
    
    # Sort by similarity and return top_k
    scored_chunks.sort(key=lambda x: x['similarity'], reverse=True)
    return scored_chunks[:top_k]


def generate_chat_response(
    query: str,
    context_chunks: List[Dict[str, Any]],
    chat_history: List[Dict[str, str]] = None
) -> str:
    """
    Generate a chat response using Ollama with RAG context.
    
    Args:
        query: User's question
        context_chunks: Retrieved context chunks
        chat_history: Previous messages in the conversation
        
    Returns:
        Generated response text
    """
    # Build context from chunks
    context_parts = []
    for i, chunk in enumerate(context_chunks, 1):
        context_parts.append(f"[Zdroj {i}: {chunk['document_name']}]\n{chunk['content']}")
    
    context_text = "\n\n".join(context_parts)
    
    # Build the prompt
    system_prompt = """Si AI asistent pre projektový manažment. Odpovedaj na otázky používateľa na základe poskytnutého kontextu z dokumentov projektu.

Pravidlá:
1. Odpovedaj len na základe poskytnutého kontextu
2. Ak informácia nie je v kontexte, povedz to
3. Odkazuj na konkrétne zdroje (napr. "Podľa dokumentu X...")
4. Odpovedaj v slovenčine
5. Buď stručný ale presný"""

    user_message = f"""Kontext z dokumentov:
{context_text}

Otázka používateľa: {query}

Odpoveď:"""

    # Build messages for Ollama
    messages = [{"role": "system", "content": system_prompt}]
    
    # Add chat history if provided
    if chat_history:
        for msg in chat_history[-6:]:  # Last 6 messages for context
            messages.append({"role": msg['role'], "content": msg['content']})
    
    messages.append({"role": "user", "content": user_message})
    
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": CHAT_MODEL,
                "messages": messages,
                "stream": False
            },
            timeout=120
        )
        response.raise_for_status()
        data = response.json()
        return data.get('message', {}).get('content', 'Nepodarilo sa vygenerovať odpoveď.')
    except requests.exceptions.RequestException as e:
        print(f"Chat generation failed: {e}")
        return f"Chyba pri generovaní odpovede: {str(e)}"


def process_document(
    db: sqlite3.Connection,
    document_id: int,
    file_path: str,
    mime_type: str
) -> Tuple[bool, str]:
    """
    Process a document: extract text, chunk, and generate embeddings.
    
    Args:
        db: Database connection
        document_id: ID of the document in the database
        file_path: Path to the document file
        mime_type: MIME type of the document
        
    Returns:
        Tuple of (success, message)
    """
    try:
        # Extract text
        text = extract_text(file_path, mime_type)
        
        if not text or not text.strip():
            return False, "No text could be extracted from the document"
        
        # Update document with extracted text
        db.execute(
            'UPDATE documents SET extracted_text = ? WHERE id = ?',
            (text, document_id)
        )
        
        # Chunk the text
        chunks = chunk_text(text)
        
        if not chunks:
            return False, "No chunks could be created from the document"
        
        # Store chunks and generate embeddings
        for chunk in chunks:
            # Insert chunk
            cursor = db.execute('''
                INSERT INTO chunks (document_id, chunk_index, content, char_start, char_end)
                VALUES (?, ?, ?, ?, ?)
            ''', (document_id, chunk['chunk_index'], chunk['content'],
                  chunk['char_start'], chunk['char_end']))
            chunk_id = cursor.lastrowid
            
            # Generate and store embedding
            embedding = generate_embedding(chunk['content'])
            
            if embedding:
                db.execute('''
                    INSERT INTO embeddings (chunk_id, embedding, model_name)
                    VALUES (?, ?, ?)
                ''', (chunk_id, embedding_to_bytes(embedding), EMBEDDING_MODEL))
        
        db.commit()
        return True, f"Successfully processed {len(chunks)} chunks"
        
    except Exception as e:
        db.rollback()
        return False, str(e)


def check_ollama_status() -> Tuple[bool, str]:
    """
    Check if Ollama is running and required models are available.
    
    Returns:
        Tuple of (is_available, status_message)
    """
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        response.raise_for_status()
        data = response.json()
        
        models = [m['name'] for m in data.get('models', [])]
        
        missing = []
        # Check for embedding model (may have :latest suffix)
        if not any(EMBEDDING_MODEL in m for m in models):
            missing.append(EMBEDDING_MODEL)
        # Check for chat model
        if not any(CHAT_MODEL in m for m in models):
            missing.append(CHAT_MODEL)
        
        if missing:
            return False, f"Missing models: {', '.join(missing)}"
        
        return True, "Ollama is ready"
        
    except requests.exceptions.RequestException as e:
        return False, f"Ollama is not available: {str(e)}"


def calculate_checksum(file_path: str) -> str:
    """Calculate SHA256 checksum of a file."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

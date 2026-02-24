"""
Text chunking utilities for processing long transcripts.
Splits text into manageable chunks for LLM processing.
"""

import logging
from typing import List, Tuple
import re

logger = logging.getLogger(__name__)


class TextChunker:
    """Handles intelligent text chunking for long documents."""
    
    def __init__(
        self,
        chunk_size: int = 2000,
        overlap: int = 200,
        preserve_sentences: bool = True
    ):
        """
        Initialize the text chunker.
        
        Args:
            chunk_size: Target size of each chunk in characters
            overlap: Number of characters to overlap between chunks
            preserve_sentences: Whether to preserve sentence boundaries
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.preserve_sentences = preserve_sentences
    
    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: The text to chunk
            
        Returns:
            List[str]: List of text chunks
        """
        if not text:
            return []
        
        if len(text) <= self.chunk_size:
            return [text]
        
        if self.preserve_sentences:
            return self._chunk_by_sentences(text)
        else:
            return self._chunk_by_size(text)
    
    def _chunk_by_size(self, text: str) -> List[str]:
        """
        Simple chunking by character count.
        
        Args:
            text: The text to chunk
            
        Returns:
            List[str]: List of chunks
        """
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - self.overlap
        
        return chunks
    
    def _chunk_by_sentences(self, text: str) -> List[str]:
        """
        Chunk text while preserving sentence boundaries.
        
        Args:
            text: The text to chunk
            
        Returns:
            List[str]: List of chunks preserving sentences
        """
        # Split into sentences using regex
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = []
        current_size = 0
        
        for sentence in sentences:
            sentence_size = len(sentence)
            
            # If adding this sentence exceeds chunk size and we have content
            if current_size + sentence_size > self.chunk_size and current_chunk:
                # Save current chunk
                chunks.append(' '.join(current_chunk))
                
                # Start new chunk with overlap
                # Keep last few sentences for context
                overlap_sentences = []
                overlap_size = 0
                
                for prev_sentence in reversed(current_chunk):
                    if overlap_size + len(prev_sentence) <= self.overlap:
                        overlap_sentences.insert(0, prev_sentence)
                        overlap_size += len(prev_sentence)
                    else:
                        break
                
                current_chunk = overlap_sentences
                current_size = overlap_size
            
            # Add sentence to current chunk
            current_chunk.append(sentence)
            current_size += sentence_size
        
        # Add the last chunk
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def chunk_with_metadata(
        self,
        text: str,
        metadata: dict = None
    ) -> List[Tuple[str, dict]]:
        """
        Chunk text and attach metadata to each chunk.
        
        Args:
            text: The text to chunk
            metadata: Metadata to attach to chunks
            
        Returns:
            List[Tuple[str, dict]]: List of (chunk, metadata) tuples
        """
        chunks = self.chunk_text(text)
        metadata = metadata or {}
        
        result = []
        for i, chunk in enumerate(chunks):
            chunk_meta = {
                **metadata,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "chunk_size": len(chunk)
            }
            result.append((chunk, chunk_meta))
        
        return result


def create_chunker(
    chunk_size: int = 2000,
    overlap: int = 200
) -> TextChunker:
    """
    Factory function to create a TextChunker instance.
    
    Args:
        chunk_size: Target size of each chunk
        overlap: Overlap between chunks
        
    Returns:
        TextChunker: Configured chunker instance
    """
    return TextChunker(chunk_size=chunk_size, overlap=overlap)

"""Tests for memory module."""

import pytest
from memory.short_term import ShortTermMemory


class TestShortTermMemory:
    """Tests for short-term memory."""
    
    def test_add_message(self):
        """Test adding messages to memory."""
        memory = ShortTermMemory(max_messages=5)
        
        memory.add_message("user", "Hello")
        memory.add_message("assistant", "Hi there!")
        
        assert len(memory) == 2
    
    def test_get_messages(self):
        """Test retrieving messages."""
        memory = ShortTermMemory(max_messages=5)
        
        memory.add_message("user", "Message 1")
        memory.add_message("assistant", "Response 1")
        memory.add_message("user", "Message 2")
        
        messages = memory.get_messages()
        assert len(messages) == 3
        assert messages[0]["content"] == "Message 1"
        assert messages[1]["content"] == "Response 1"
    
    def test_max_messages_limit(self):
        """Test that memory respects max_messages limit."""
        memory = ShortTermMemory(max_messages=3)
        
        for i in range(5):
            memory.add_message("user", f"Message {i}")
        
        # Should only keep last 3 messages
        assert len(memory) == 3
        messages = memory.get_messages()
        assert messages[0]["content"] == "Message 2"
        assert messages[2]["content"] == "Message 4"
    
    def test_get_conversation_history(self):
        """Test getting conversation history in LLM format."""
        memory = ShortTermMemory()
        
        memory.add_message("user", "Hello")
        memory.add_message("assistant", "Hi!")
        
        history = memory.get_conversation_history()
        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[0]["content"] == "Hello"
    
    def test_get_context_string(self):
        """Test getting context as formatted string."""
        memory = ShortTermMemory()
        
        memory.add_message("user", "What's 2+2?")
        memory.add_message("assistant", "4")
        
        context = memory.get_context_string()
        assert "User: What's 2+2?" in context
        assert "Assistant: 4" in context
    
    def test_clear(self):
        """Test clearing memory."""
        memory = ShortTermMemory()
        
        memory.add_message("user", "Test")
        assert len(memory) == 1
        
        memory.clear()
        assert len(memory) == 0
    
    def test_get_last_n_messages(self):
        """Test getting last N messages."""
        memory = ShortTermMemory(max_messages=10)
        
        for i in range(5):
            memory.add_message("user", f"Message {i}")
        
        last_2 = memory.get_messages(last_n=2)
        assert len(last_2) == 2
        assert last_2[0]["content"] == "Message 3"
        assert last_2[1]["content"] == "Message 4"


# Note: Long-term memory tests require chromadb and sentence-transformers
# These tests are skipped if dependencies are not installed

try:
    from memory.long_term import LongTermMemory
    LONG_TERM_AVAILABLE = True
except ImportError:
    LONG_TERM_AVAILABLE = False


@pytest.mark.skipif(not LONG_TERM_AVAILABLE, reason="Long-term memory dependencies not installed")
class TestLongTermMemory:
    """Tests for long-term memory."""
    
    @pytest.fixture
    def memory(self, tmp_path):
        """Create long-term memory with temp directory."""
        return LongTermMemory(
            persist_directory=str(tmp_path / "memory"),
            collection_name="test_memory"
        )
    
    def test_add_and_search(self, memory):
        """Test adding and searching memories."""
        # Add memories
        memory.add("Python is a programming language", memory_type="knowledge")
        memory.add("JavaScript is used for web development", memory_type="knowledge")
        
        # Search
        results = memory.search("programming language", n_results=2)
        assert len(results) > 0
        assert any("Python" in r["content"] for r in results)
    
    def test_memory_types(self, memory):
        """Test filtering by memory type."""
        memory.add("User prefers concise answers", memory_type="preference")
        memory.add("Task completed successfully", memory_type="experience")
        memory.add("Python uses indentation", memory_type="knowledge")
        
        # Search for specific type
        prefs = memory.search("user answers", n_results=5, memory_type="preference")
        
        # Should find the preference
        assert len(prefs) > 0
        assert any("preference" in r["content"] or "prefers" in r["content"] for r in prefs)
    
    def test_get_by_id(self, memory):
        """Test retrieving memory by ID."""
        memory_id = memory.add("Test content", memory_type="knowledge")
        
        retrieved = memory.get_by_id(memory_id)
        assert retrieved is not None
        assert retrieved["content"] == "Test content"
    
    def test_delete_memory(self, memory):
        """Test deleting memories."""
        memory_id = memory.add("To be deleted", memory_type="knowledge")
        
        assert memory.get_by_id(memory_id) is not None
        
        memory.delete(memory_id)
        assert memory.get_by_id(memory_id) is None
    
    def test_get_all_memories(self, memory):
        """Test getting all memories."""
        memory.add("Memory 1", memory_type="knowledge")
        memory.add("Memory 2", memory_type="knowledge")
        memory.add("Memory 3", memory_type="knowledge")
        
        all_memories = memory.get_all_memories()
        assert len(all_memories) >= 3
    
    def test_clear(self, memory):
        """Test clearing all memories."""
        memory.add("Test 1", memory_type="knowledge")
        memory.add("Test 2", memory_type="knowledge")
        
        assert len(memory) >= 2
        
        memory.clear()
        assert len(memory) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

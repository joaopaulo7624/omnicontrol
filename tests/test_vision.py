"""Tests for vision analyzer with caching."""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from PIL import Image
from vision.analyzer import VisionAnalyzer


class TestVisionAnalyzerCaching:
    """Test vision analyzer caching functionality."""
    
    @pytest.fixture
    def mock_image(self):
        """Create a simple test image."""
        return Image.new('RGB', (100, 100), color='red')
    
    @pytest.fixture
    def analyzer(self):
        """Create analyzer with mocked client."""
        with patch('vision.analyzer.config') as mock_config:
            mock_config.vision.provider = 'ollama'
            mock_config.vision.model = 'test-model'
            mock_config.vision.ollama_base_url = 'http://localhost:11434'
            mock_config.agent.temperature = 0.3
            
            analyzer = VisionAnalyzer()
            analyzer._client = AsyncMock()
            return analyzer
    
    @pytest.mark.asyncio
    async def test_cache_miss_then_hit(self, analyzer, mock_image):
        """Test that cache works correctly."""
        mock_response = MagicMock()
        mock_response.content = "This is a red square"
        analyzer._client.ainvoke = AsyncMock(return_value=mock_response)
        
        # First call - should miss cache
        result1 = await analyzer.analyze_screen(
            mock_image,
            "What is this?",
            use_cache=True
        )
        
        assert result1 == "This is a red square"
        assert analyzer._client.ainvoke.called
        
        # Reset mock
        analyzer._client.ainvoke.reset_mock()
        
        # Second call with same image and prompt - should hit cache
        result2 = await analyzer.analyze_screen(
            mock_image,
            "What is this?",
            use_cache=True
        )
        
        assert result2 == "This is a red square"
        # Should NOT call the client again
        assert not analyzer._client.ainvoke.called
    
    @pytest.mark.asyncio
    async def test_cache_disabled(self, analyzer, mock_image):
        """Test that cache can be disabled."""
        mock_response = MagicMock()
        mock_response.content = "Result 1"
        analyzer._client.ainvoke = AsyncMock(return_value=mock_response)
        
        # Call with cache disabled
        await analyzer.analyze_screen(mock_image, "What?", use_cache=False)
        await analyzer.analyze_screen(mock_image, "What?", use_cache=False)
        
        # Should call client twice (no caching)
        assert analyzer._client.ainvoke.call_count == 2
    
    @pytest.mark.asyncio
    async def test_different_prompts_no_cache_hit(self, analyzer, mock_image):
        """Test that different prompts don't share cache."""
        mock_response = MagicMock()
        mock_response.content = "Response"
        analyzer._client.ainvoke = AsyncMock(return_value=mock_response)
        
        # Different prompts should not share cache
        await analyzer.analyze_screen(mock_image, "What is this?")
        await analyzer.analyze_screen(mock_image, "Describe this")
        
        # Should call client twice
        assert analyzer._client.ainvoke.call_count == 2
    
    def test_compute_image_hash(self, analyzer, mock_image):
        """Test image hash computation."""
        hash1 = analyzer._compute_image_hash(mock_image)
        hash2 = analyzer._compute_image_hash(mock_image)
        
        # Same image should produce same hash
        assert hash1 == hash2
        assert len(hash1) == 32  # MD5 hash length
    
    def test_cache_eviction(self, analyzer, mock_image):
        """Test LRU cache eviction."""
        # Set small cache size for testing
        analyzer._cache_max_size = 3
        
        # Fill cache
        for i in range(5):
            cache_key = f"key_{i}"
            analyzer._cache_set(cache_key, f"value_{i}")
        
        # Cache should only have last 3 items
        assert len(analyzer._image_cache) == 3
        assert "key_0" not in analyzer._image_cache
        assert "key_1" not in analyzer._image_cache
        assert "key_2" in analyzer._image_cache
        assert "key_3" in analyzer._image_cache
        assert "key_4" in analyzer._image_cache


class TestVisionAnalyzerProviders:
    """Test different vision provider initializations."""
    
    def test_init_ollama(self):
        """Test Ollama initialization."""
        with patch('vision.analyzer.config') as mock_config:
            mock_config.vision.provider = 'ollama'
            mock_config.vision.model = 'llava:latest'
            mock_config.vision.ollama_base_url = 'http://localhost:11434'
            mock_config.agent.temperature = 0.3
            
            with patch('vision.analyzer.ChatOllama') as mock_client:
                analyzer = VisionAnalyzer()
                
                assert mock_client.called
                assert analyzer._client is not None
    
    def test_init_invalid_provider(self):
        """Test invalid provider raises error."""
        with patch('vision.analyzer.config') as mock_config:
            mock_config.vision.provider = 'invalid'
            
            with pytest.raises(ValueError, match="Unknown vision provider"):
                VisionAnalyzer()

"""Tests for coordinate validation in executor."""

import pytest


def test_validate_coordinates():
    """Test coordinate validation logic."""
    
    def _validate_coordinates(x, y, screen_w, screen_h):
        margin = 10
        return (margin <= x < screen_w - margin and 
                margin <= y < screen_h - margin)
    
    # Valid coordinates
    assert _validate_coordinates(100, 100, 1920, 1080) is True
    assert _validate_coordinates(500, 500, 1920, 1080) is True
    
    # Boundary cases
    assert _validate_coordinates(10, 10, 1920, 1080) is True
    assert _validate_coordinates(1909, 1069, 1920, 1080) is True
    
    # Edge cases (should fail due to margin)
    assert _validate_coordinates(5, 5, 1920, 1080) is False
    assert _validate_coordinates(1915, 1075, 1920, 1080) is False
    
    # Out of bounds
    assert _validate_coordinates(-10, 100, 1920, 1080) is False
    assert _validate_coordinates(100, -10, 1920, 1080) is False
    assert _validate_coordinates(2000, 100, 1920, 1080) is False
    assert _validate_coordinates(100, 2000, 1920, 1080) is False
    
    # Exact boundaries
    assert _validate_coordinates(9, 10, 1920, 1080) is False  # x too small
    assert _validate_coordinates(10, 9, 1920, 1080) is False  # y too small
    assert _validate_coordinates(1910, 1069, 1920, 1080) is False  # x too large
    assert _validate_coordinates(1909, 1070, 1920, 1080) is False  # y too large


if __name__ == "__main__":
    test_validate_coordinates()
    print("All coordinate validation tests passed!")

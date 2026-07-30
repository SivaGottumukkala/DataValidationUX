"""
Unit tests for Text File Processor - Word/Character-Level Diff
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
from pathlib import Path
import tempfile


# ============================================================================
# 🔴 RED: Text File Processor Tests
# ============================================================================

def test_text_file_processor_exists():
    """Test that TextFileProcessor class can be imported"""
    from app.utils.text_file_processor import TextFileProcessor
    assert TextFileProcessor is not None


def test_identical_files():
    """Test comparing two identical text files"""
    from app.utils.text_file_processor import TextFileProcessor

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f1:
        f1.write("Hello World\nThis is a test\n")
        file1 = f1.name

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f2:
        f2.write("Hello World\nThis is a test\n")
        file2 = f2.name

    try:
        processor = TextFileProcessor()
        result = processor.compare_files(file1, file2)

        assert result['status'] == 'IDENTICAL'
        assert result['total_differences'] == 0
    finally:
        Path(file1).unlink()
        Path(file2).unlink()


def test_different_files_line_level():
    """Test comparing files with line-level differences"""
    from app.utils.text_file_processor import TextFileProcessor

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f1:
        f1.write("Line 1\nLine 2\nLine 3\n")
        file1 = f1.name

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f2:
        f2.write("Line 1\nLine 2 Modified\nLine 3\n")
        file2 = f2.name

    try:
        processor = TextFileProcessor()
        result = processor.compare_files(file1, file2)

        assert result['status'] == 'DIFFERENT'
        assert result['total_differences'] > 0
    finally:
        Path(file1).unlink()
        Path(file2).unlink()


def test_word_level_diff():
    """Test word-level difference detection"""
    from app.utils.text_file_processor import TextFileProcessor

    source_text = "The quick brown fox jumps"
    target_text = "The quick red fox jumps"

    processor = TextFileProcessor()
    result = processor.compare_text(source_text, target_text, diff_level='word')

    assert result['status'] == 'DIFFERENT'
    assert 'differences' in result

    # Should detect "brown" -> "red" change
    diffs = result['differences']
    assert len(diffs) > 0


def test_character_level_diff():
    """Test character-level difference detection"""
    from app.utils.text_file_processor import TextFileProcessor

    source_text = "Hello World"
    target_text = "Hello Wrld"  # Missing 'o'

    processor = TextFileProcessor()
    result = processor.compare_text(source_text, target_text, diff_level='character')

    assert result['status'] == 'DIFFERENT'
    assert 'differences' in result


def test_line_added():
    """Test detection of added lines"""
    from app.utils.text_file_processor import TextFileProcessor

    source_text = "Line 1\nLine 2\n"
    target_text = "Line 1\nLine 2\nLine 3\n"

    processor = TextFileProcessor()
    result = processor.compare_text(source_text, target_text, diff_level='line')

    assert result['status'] == 'DIFFERENT'
    assert result['lines_added'] == 1


def test_line_removed():
    """Test detection of removed lines"""
    from app.utils.text_file_processor import TextFileProcessor

    source_text = "Line 1\nLine 2\nLine 3\n"
    target_text = "Line 1\nLine 3\n"

    processor = TextFileProcessor()
    result = processor.compare_text(source_text, target_text, diff_level='line')

    assert result['status'] == 'DIFFERENT'
    assert result['lines_removed'] == 1


def test_empty_files():
    """Test comparing empty files"""
    from app.utils.text_file_processor import TextFileProcessor

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f1:
        f1.write("")
        file1 = f1.name

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f2:
        f2.write("")
        file2 = f2.name

    try:
        processor = TextFileProcessor()
        result = processor.compare_files(file1, file2)

        assert result['status'] == 'IDENTICAL'
    finally:
        Path(file1).unlink()
        Path(file2).unlink()


def test_whitespace_handling():
    """Test handling of whitespace differences"""
    from app.utils.text_file_processor import TextFileProcessor

    source_text = "Hello World"
    target_text = "Hello  World"  # Extra space

    processor = TextFileProcessor()
    result = processor.compare_text(source_text, target_text, diff_level='character')

    assert result['status'] == 'DIFFERENT'


def test_diff_report_format():
    """Test that diff report has required fields"""
    from app.utils.text_file_processor import TextFileProcessor

    source_text = "Line 1"
    target_text = "Line 2"

    processor = TextFileProcessor()
    result = processor.compare_text(source_text, target_text)

    # Required fields
    assert 'status' in result
    assert 'total_differences' in result
    assert 'differences' in result


def test_unified_diff_format():
    """Test generation of unified diff format"""
    from app.utils.text_file_processor import TextFileProcessor

    source_text = "Line 1\nLine 2\nLine 3\n"
    target_text = "Line 1\nLine 2 Modified\nLine 3\n"

    processor = TextFileProcessor()
    result = processor.compare_text(source_text, target_text, include_unified_diff=True)

    assert 'unified_diff' in result
    assert result['unified_diff'] is not None


def test_large_file_handling():
    """Test handling of large text files"""
    from app.utils.text_file_processor import TextFileProcessor

    # Create large text content (1000 lines)
    source_text = "\n".join([f"Line {i}" for i in range(1000)])
    target_text = "\n".join([f"Line {i}" if i != 500 else "Line 500 Modified" for i in range(1000)])

    processor = TextFileProcessor()
    result = processor.compare_text(source_text, target_text)

    assert result['status'] == 'DIFFERENT'
    assert result['total_differences'] > 0


def test_file_not_found():
    """Test handling of non-existent files"""
    from app.utils.text_file_processor import TextFileProcessor

    processor = TextFileProcessor()

    with pytest.raises(FileNotFoundError):
        processor.compare_files("nonexistent1.txt", "nonexistent2.txt")


def test_diff_statistics():
    """Test that statistics are correctly calculated"""
    from app.utils.text_file_processor import TextFileProcessor

    source_text = "Line 1\nLine 2\nLine 3\n"
    target_text = "Line 1\nLine 2 Modified\nLine 4\n"

    processor = TextFileProcessor()
    result = processor.compare_text(source_text, target_text, diff_level='line')

    assert 'statistics' in result
    stats = result['statistics']
    assert 'total_lines_source' in stats
    assert 'total_lines_target' in stats
    assert 'lines_changed' in stats


def test_preserve_line_numbers():
    """Test that line numbers are preserved in diff output"""
    from app.utils.text_file_processor import TextFileProcessor

    source_text = "Line 1\nLine 2\nLine 3\n"
    target_text = "Line 1\nLine 2 Modified\nLine 3\n"

    processor = TextFileProcessor()
    result = processor.compare_text(source_text, target_text, diff_level='line')

    # Differences should include line numbers
    for diff in result['differences']:
        assert 'line_number' in diff or 'source_line' in diff

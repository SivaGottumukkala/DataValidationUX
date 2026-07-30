"""
Text File Processor - Word/Character-Level Diff Comparison
Compares text files (notepad to notepad) with detailed difference detection

🟢 GREEN PHASE: Implementation to pass tests
"""

import difflib
from typing import Dict, Any, List, Optional
from pathlib import Path


class TextFileProcessor:
    """
    Compare text files with word-level, character-level, or line-level differences.

    Use case: Compare notepad files, detect exact changes at different granularities.
    """

    def __init__(self):
        """Initialize TextFileProcessor"""
        pass

    def compare_files(
        self,
        source_file: str,
        target_file: str,
        diff_level: str = 'line',
        include_unified_diff: bool = False
    ) -> Dict[str, Any]:
        """
        Compare two text files

        Args:
            source_file: Path to source file
            target_file: Path to target file
            diff_level: 'line', 'word', or 'character'
            include_unified_diff: Include unified diff format in output

        Returns:
            Dictionary containing comparison results

        Raises:
            FileNotFoundError: If either file doesn't exist
        """
        source_path = Path(source_file)
        target_path = Path(target_file)

        if not source_path.exists():
            raise FileNotFoundError(f"Source file not found: {source_file}")
        if not target_path.exists():
            raise FileNotFoundError(f"Target file not found: {target_file}")

        # Read file contents
        with open(source_path, 'r', encoding='utf-8') as f:
            source_text = f.read()

        with open(target_path, 'r', encoding='utf-8') as f:
            target_text = f.read()

        return self.compare_text(
            source_text,
            target_text,
            diff_level=diff_level,
            include_unified_diff=include_unified_diff
        )

    def compare_text(
        self,
        source_text: str,
        target_text: str,
        diff_level: str = 'line',
        include_unified_diff: bool = False
    ) -> Dict[str, Any]:
        """
        Compare two text strings

        Args:
            source_text: Source text content
            target_text: Target text content
            diff_level: 'line', 'word', or 'character'
            include_unified_diff: Include unified diff format in output

        Returns:
            Dictionary containing:
            {
                "status": "IDENTICAL" | "DIFFERENT",
                "total_differences": int,
                "differences": [list of diffs],
                "lines_added": int,
                "lines_removed": int,
                "statistics": {...},
                "unified_diff": str (optional)
            }
        """
        if source_text == target_text:
            return {
                "status": "IDENTICAL",
                "total_differences": 0,
                "differences": [],
                "lines_added": 0,
                "lines_removed": 0,
                "statistics": {
                    "total_lines_source": source_text.count('\n') + 1 if source_text else 0,
                    "total_lines_target": target_text.count('\n') + 1 if target_text else 0,
                    "lines_changed": 0
                }
            }

        # Route to appropriate diff method
        if diff_level == 'line':
            return self._compare_lines(source_text, target_text, include_unified_diff)
        elif diff_level == 'word':
            return self._compare_words(source_text, target_text, include_unified_diff)
        elif diff_level == 'character':
            return self._compare_characters(source_text, target_text, include_unified_diff)
        else:
            raise ValueError(f"Invalid diff_level: {diff_level}. Must be 'line', 'word', or 'character'")

    def _compare_lines(
        self,
        source_text: str,
        target_text: str,
        include_unified_diff: bool
    ) -> Dict[str, Any]:
        """Compare at line level"""
        source_lines = source_text.splitlines(keepends=True)
        target_lines = target_text.splitlines(keepends=True)

        # Use difflib for line comparison
        differ = difflib.Differ()
        diff = list(differ.compare(source_lines, target_lines))

        differences = []
        lines_added = 0
        lines_removed = 0
        lines_changed = 0

        source_line_num = 0
        target_line_num = 0

        for line in diff:
            if line.startswith('- '):
                # Line removed from source
                lines_removed += 1
                lines_changed += 1
                differences.append({
                    "type": "removed",
                    "line_number": source_line_num,
                    "source_line": source_line_num,
                    "content": line[2:].rstrip('\n')
                })
                source_line_num += 1
            elif line.startswith('+ '):
                # Line added in target
                lines_added += 1
                lines_changed += 1
                differences.append({
                    "type": "added",
                    "line_number": target_line_num,
                    "target_line": target_line_num,
                    "content": line[2:].rstrip('\n')
                })
                target_line_num += 1
            elif line.startswith('? '):
                # Hint line (skip)
                continue
            else:
                # Unchanged line
                source_line_num += 1
                target_line_num += 1

        result = {
            "status": "DIFFERENT",
            "total_differences": len(differences),
            "differences": differences,
            "lines_added": lines_added,
            "lines_removed": lines_removed,
            "statistics": {
                "total_lines_source": len(source_lines),
                "total_lines_target": len(target_lines),
                "lines_changed": lines_changed
            }
        }

        if include_unified_diff:
            unified = difflib.unified_diff(
                source_lines,
                target_lines,
                fromfile='source',
                tofile='target',
                lineterm=''
            )
            result['unified_diff'] = '\n'.join(unified)

        return result

    def _compare_words(
        self,
        source_text: str,
        target_text: str,
        include_unified_diff: bool
    ) -> Dict[str, Any]:
        """Compare at word level"""
        # Split into words (preserving positions)
        source_words = source_text.split()
        target_words = target_text.split()

        # Use SequenceMatcher for word-level comparison
        matcher = difflib.SequenceMatcher(None, source_words, target_words)
        differences = []

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'replace':
                differences.append({
                    "type": "changed",
                    "source_words": ' '.join(source_words[i1:i2]),
                    "target_words": ' '.join(target_words[j1:j2]),
                    "source_position": (i1, i2),
                    "target_position": (j1, j2)
                })
            elif tag == 'delete':
                differences.append({
                    "type": "removed",
                    "source_words": ' '.join(source_words[i1:i2]),
                    "source_position": (i1, i2)
                })
            elif tag == 'insert':
                differences.append({
                    "type": "added",
                    "target_words": ' '.join(target_words[j1:j2]),
                    "target_position": (j1, j2)
                })

        result = {
            "status": "DIFFERENT",
            "total_differences": len(differences),
            "differences": differences,
            "lines_added": 0,
            "lines_removed": 0,
            "statistics": {
                "total_words_source": len(source_words),
                "total_words_target": len(target_words),
                "words_changed": len(differences)
            }
        }

        if include_unified_diff:
            # Generate unified diff at line level for word diffs
            source_lines = source_text.splitlines(keepends=True)
            target_lines = target_text.splitlines(keepends=True)
            unified = difflib.unified_diff(
                source_lines,
                target_lines,
                fromfile='source',
                tofile='target',
                lineterm=''
            )
            result['unified_diff'] = '\n'.join(unified)

        return result

    def _compare_characters(
        self,
        source_text: str,
        target_text: str,
        include_unified_diff: bool
    ) -> Dict[str, Any]:
        """Compare at character level"""
        matcher = difflib.SequenceMatcher(None, source_text, target_text)
        differences = []

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'replace':
                differences.append({
                    "type": "changed",
                    "source_chars": source_text[i1:i2],
                    "target_chars": target_text[j1:j2],
                    "source_position": (i1, i2),
                    "target_position": (j1, j2)
                })
            elif tag == 'delete':
                differences.append({
                    "type": "removed",
                    "source_chars": source_text[i1:i2],
                    "source_position": (i1, i2)
                })
            elif tag == 'insert':
                differences.append({
                    "type": "added",
                    "target_chars": target_text[j1:j2],
                    "target_position": (j1, j2)
                })

        result = {
            "status": "DIFFERENT",
            "total_differences": len(differences),
            "differences": differences,
            "lines_added": 0,
            "lines_removed": 0,
            "statistics": {
                "total_chars_source": len(source_text),
                "total_chars_target": len(target_text),
                "chars_changed": len(differences)
            }
        }

        if include_unified_diff:
            # Generate unified diff at line level
            source_lines = source_text.splitlines(keepends=True)
            target_lines = target_text.splitlines(keepends=True)
            unified = difflib.unified_diff(
                source_lines,
                target_lines,
                fromfile='source',
                tofile='target',
                lineterm=''
            )
            result['unified_diff'] = '\n'.join(unified)

        return result

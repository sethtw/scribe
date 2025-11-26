/**
 * Tests for Text Deduplication Utilities
 *
 * Implements the "Anchor Heuristic" for detecting and removing
 * duplicate words at chunk boundaries in streaming transcription.
 *
 * TDD: Tests written before implementation
 */

import { describe, it, expect } from 'vitest';
import {
  normalizeForComparison,
  tokenize,
  findOverlapAnchor,
  mergeWithDeduplication,
} from './textDeduplication';

describe('textDeduplication', () => {
  describe('normalizeForComparison', () => {
    it('should convert text to lowercase', () => {
      expect(normalizeForComparison('Hello World')).toBe('hello world');
    });

    it('should trim whitespace', () => {
      expect(normalizeForComparison('  hello  ')).toBe('hello');
    });

    it('should collapse multiple spaces into one', () => {
      expect(normalizeForComparison('hello   world')).toBe('hello world');
    });

    it('should handle empty string', () => {
      expect(normalizeForComparison('')).toBe('');
    });

    it('should handle mixed case and whitespace', () => {
      expect(normalizeForComparison('  The ROGUE   Rolls  ')).toBe('the rogue rolls');
    });
  });

  describe('tokenize', () => {
    it('should split text into words', () => {
      expect(tokenize('hello world')).toEqual(['hello', 'world']);
    });

    it('should handle single word', () => {
      expect(tokenize('hello')).toEqual(['hello']);
    });

    it('should handle empty string', () => {
      expect(tokenize('')).toEqual([]);
    });

    it('should handle multiple spaces', () => {
      expect(tokenize('hello   world')).toEqual(['hello', 'world']);
    });

    it('should preserve punctuation attached to words', () => {
      expect(tokenize('hello, world!')).toEqual(['hello,', 'world!']);
    });
  });

  describe('findOverlapAnchor', () => {
    it('should return -1 when no overlap', () => {
      const confirmed = 'the rogue rolls';
      const incoming = 'for stealth';
      expect(findOverlapAnchor(confirmed, incoming)).toBe(-1);
    });

    it('should find overlap at end of confirmed text', () => {
      // Confirmed ends with "rolls for", incoming starts with "rolls for stealth"
      const confirmed = 'the rogue rolls for';
      const incoming = 'rolls for stealth';
      // Should return index where overlap starts in incoming (0)
      expect(findOverlapAnchor(confirmed, incoming)).toBe(0);
    });

    it('should find single word overlap', () => {
      const confirmed = 'the rogue';
      const incoming = 'rogue rolls';
      expect(findOverlapAnchor(confirmed, incoming)).toBe(0);
    });

    it('should find multi-word overlap', () => {
      const confirmed = 'the rogue rolls for stealth';
      const incoming = 'rolls for stealth check';
      expect(findOverlapAnchor(confirmed, incoming)).toBe(0);
    });

    it('should handle partial word matches (no false positives)', () => {
      const confirmed = 'the rogues';
      const incoming = 'rogue rolls'; // "rogue" != "rogues"
      expect(findOverlapAnchor(confirmed, incoming)).toBe(-1);
    });

    it('should be case insensitive', () => {
      const confirmed = 'The Rogue';
      const incoming = 'rogue Rolls';
      expect(findOverlapAnchor(confirmed, incoming)).toBe(0);
    });

    it('should handle empty confirmed text', () => {
      expect(findOverlapAnchor('', 'hello world')).toBe(-1);
    });

    it('should handle empty incoming text', () => {
      expect(findOverlapAnchor('hello world', '')).toBe(-1);
    });
  });

  describe('mergeWithDeduplication', () => {
    it('should append when no overlap', () => {
      const confirmed = 'the rogue rolls';
      const incoming = 'for stealth';
      expect(mergeWithDeduplication(confirmed, incoming)).toBe(
        'the rogue rolls for stealth'
      );
    });

    it('should deduplicate single word overlap', () => {
      const confirmed = 'the rogue';
      const incoming = 'rogue rolls';
      expect(mergeWithDeduplication(confirmed, incoming)).toBe('the rogue rolls');
    });

    it('should deduplicate multi-word overlap', () => {
      const confirmed = 'the rogue rolls for';
      const incoming = 'rolls for stealth';
      expect(mergeWithDeduplication(confirmed, incoming)).toBe(
        'the rogue rolls for stealth'
      );
    });

    it('should handle empty confirmed text', () => {
      expect(mergeWithDeduplication('', 'hello world')).toBe('hello world');
    });

    it('should handle empty incoming text', () => {
      expect(mergeWithDeduplication('hello world', '')).toBe('hello world');
    });

    it('should handle complete overlap (incoming is subset)', () => {
      const confirmed = 'the rogue rolls for stealth';
      const incoming = 'rolls for stealth';
      expect(mergeWithDeduplication(confirmed, incoming)).toBe(
        'the rogue rolls for stealth'
      );
    });

    it('should preserve original casing from confirmed text', () => {
      const confirmed = 'The Rogue';
      const incoming = 'rogue Rolls for Stealth';
      // Should keep "The Rogue" and append "Rolls for Stealth"
      expect(mergeWithDeduplication(confirmed, incoming)).toBe(
        'The Rogue Rolls for Stealth'
      );
    });

    it('should handle realistic D&D transcription scenario', () => {
      // Simulating chunk boundary overlap
      const chunk1 = 'I cast fireball at the';
      const chunk2 = 'at the goblin horde';
      expect(mergeWithDeduplication(chunk1, chunk2)).toBe(
        'I cast fireball at the goblin horde'
      );
    });

    it('should handle three-word overlap', () => {
      const confirmed = 'roll for initiative now';
      const incoming = 'initiative now please';
      expect(mergeWithDeduplication(confirmed, incoming)).toBe(
        'roll for initiative now please'
      );
    });
  });

  describe('edge cases', () => {
    it('should handle punctuation in overlap detection', () => {
      const confirmed = 'hello, world';
      const incoming = 'world, how are you';
      // "world" vs "world," - should still find overlap
      expect(findOverlapAnchor(confirmed, incoming)).toBe(0);
    });

    it('should handle numbers in text', () => {
      const confirmed = 'roll a d20';
      const incoming = 'd20 for attack';
      expect(mergeWithDeduplication(confirmed, incoming)).toBe('roll a d20 for attack');
    });
  });
});

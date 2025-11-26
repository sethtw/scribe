/**
 * Tests for Silence Gate - Hallucination Prevention
 *
 * Whisper can hallucinate text during silence, producing phantom transcripts
 * like "Thank you for watching", "Subscribe", repetitive phrases, etc.
 *
 * The silence gate filters these out before they reach the UI.
 *
 * TDD: Tests written before implementation
 */

import { describe, it, expect } from 'vitest';
import {
  isHallucination,
  isRepetitivePhrase,
  isGenericFiller,
  isSuspiciouslyShort,
  filterHallucinations,
} from './silenceGate';
import type { AlignedSegment } from '../types/transcript';

// Helper to create test segments
const createSegment = (overrides: Partial<AlignedSegment> = {}): AlignedSegment => ({
  start: 0,
  end: 1,
  text: 'Test text',
  speaker_id: 'speaker_0',
  confidence: 0.95,
  is_overlap: false,
  is_final: true,
  ...overrides,
});

describe('silenceGate', () => {
  describe('isGenericFiller', () => {
    it('should detect "Thank you for watching"', () => {
      expect(isGenericFiller('Thank you for watching')).toBe(true);
    });

    it('should detect "Thanks for watching"', () => {
      expect(isGenericFiller('Thanks for watching')).toBe(true);
    });

    it('should detect "Subscribe" messages', () => {
      expect(isGenericFiller('Please subscribe')).toBe(true);
      expect(isGenericFiller('Subscribe to my channel')).toBe(true);
    });

    it('should detect "Like and subscribe"', () => {
      expect(isGenericFiller('Like and subscribe')).toBe(true);
    });

    it('should detect standalone punctuation/symbols', () => {
      expect(isGenericFiller('...')).toBe(true);
      expect(isGenericFiller('.')).toBe(true);
      expect(isGenericFiller('♪')).toBe(true);
      expect(isGenericFiller('♪♪')).toBe(true);
      expect(isGenericFiller('[Music]')).toBe(true);
      expect(isGenericFiller('(music)')).toBe(true);
    });

    it('should detect silence markers', () => {
      expect(isGenericFiller('[silence]')).toBe(true);
      expect(isGenericFiller('(silence)')).toBe(true);
      expect(isGenericFiller('[inaudible]')).toBe(true);
    });

    it('should NOT flag legitimate D&D content', () => {
      expect(isGenericFiller('I cast fireball')).toBe(false);
      expect(isGenericFiller('Roll for initiative')).toBe(false);
      expect(isGenericFiller('The rogue rolls for stealth')).toBe(false);
    });

    it('should be case insensitive', () => {
      expect(isGenericFiller('THANK YOU FOR WATCHING')).toBe(true);
      expect(isGenericFiller('thank you for watching')).toBe(true);
    });
  });

  describe('isRepetitivePhrase', () => {
    it('should detect repeated words', () => {
      expect(isRepetitivePhrase('the the the the')).toBe(true);
      expect(isRepetitivePhrase('um um um um um')).toBe(true);
    });

    it('should detect repeated short phrases', () => {
      expect(isRepetitivePhrase('you know you know you know')).toBe(true);
    });

    it('should NOT flag normal speech patterns', () => {
      expect(isRepetitivePhrase('I roll to attack the goblin')).toBe(false);
      expect(isRepetitivePhrase('The the dragon breathes fire')).toBe(false); // Single repeat OK
    });

    it('should detect extreme repetition', () => {
      expect(isRepetitivePhrase('a a a a a a a')).toBe(true);
    });

    it('should handle empty string', () => {
      expect(isRepetitivePhrase('')).toBe(false);
    });
  });

  describe('isSuspiciouslyShort', () => {
    it('should flag very short segments with low confidence', () => {
      expect(isSuspiciouslyShort('Hi', 0.5)).toBe(true);
      expect(isSuspiciouslyShort('Ok', 0.4)).toBe(true);
    });

    it('should NOT flag short segments with high confidence', () => {
      expect(isSuspiciouslyShort('Hi', 0.95)).toBe(false);
      expect(isSuspiciouslyShort('Yes', 0.9)).toBe(false);
    });

    it('should NOT flag longer segments even with low confidence', () => {
      expect(isSuspiciouslyShort('I cast fireball at the dragon', 0.5)).toBe(false);
    });

    it('should handle empty string', () => {
      expect(isSuspiciouslyShort('', 0.5)).toBe(true);
    });
  });

  describe('isHallucination', () => {
    it('should detect generic filler as hallucination', () => {
      const segment = createSegment({
        text: 'Thank you for watching',
        confidence: 0.8,
      });
      expect(isHallucination(segment)).toBe(true);
    });

    it('should detect repetitive phrase as hallucination', () => {
      const segment = createSegment({
        text: 'um um um um um um',
        confidence: 0.6,
      });
      expect(isHallucination(segment)).toBe(true);
    });

    it('should detect suspiciously short low-confidence as hallucination', () => {
      const segment = createSegment({
        text: 'Hm',
        confidence: 0.3,
      });
      expect(isHallucination(segment)).toBe(true);
    });

    it('should NOT flag legitimate content', () => {
      const segment = createSegment({
        text: 'The rogue sneaks past the guard',
        confidence: 0.92,
      });
      expect(isHallucination(segment)).toBe(false);
    });

    it('should NOT flag short high-confidence phrases', () => {
      const segment = createSegment({
        text: 'Yes!',
        confidence: 0.95,
      });
      expect(isHallucination(segment)).toBe(false);
    });

    it('should detect music notation as hallucination', () => {
      const segment = createSegment({
        text: '♪ ♪ ♪',
        confidence: 0.7,
      });
      expect(isHallucination(segment)).toBe(true);
    });

    it('should handle very low confidence threshold', () => {
      const segment = createSegment({
        text: 'Something vague',
        confidence: 0.2,
      });
      // Very low confidence alone should raise suspicion
      expect(isHallucination(segment)).toBe(true);
    });
  });

  describe('filterHallucinations', () => {
    it('should filter out hallucinated segments', () => {
      const segments: AlignedSegment[] = [
        createSegment({ text: 'I roll for initiative', confidence: 0.95, start: 0, end: 2 }),
        createSegment({ text: 'Thank you for watching', confidence: 0.6, start: 2, end: 4 }),
        createSegment({ text: 'The goblin attacks', confidence: 0.92, start: 4, end: 6 }),
      ];

      const filtered = filterHallucinations(segments);
      expect(filtered).toHaveLength(2);
      expect(filtered[0].text).toBe('I roll for initiative');
      expect(filtered[1].text).toBe('The goblin attacks');
    });

    it('should return empty array when all are hallucinations', () => {
      const segments: AlignedSegment[] = [
        createSegment({ text: 'Thank you for watching', confidence: 0.5 }),
        createSegment({ text: '...', confidence: 0.3 }),
      ];

      const filtered = filterHallucinations(segments);
      expect(filtered).toHaveLength(0);
    });

    it('should return all segments when none are hallucinations', () => {
      const segments: AlignedSegment[] = [
        createSegment({ text: 'Roll a d20', confidence: 0.95 }),
        createSegment({ text: 'Natural 20!', confidence: 0.98 }),
      ];

      const filtered = filterHallucinations(segments);
      expect(filtered).toHaveLength(2);
    });

    it('should handle empty array', () => {
      expect(filterHallucinations([])).toEqual([]);
    });

    it('should preserve segment order', () => {
      const segments: AlignedSegment[] = [
        createSegment({ text: 'First', start: 0, confidence: 0.9 }),
        createSegment({ text: '[silence]', start: 1, confidence: 0.5 }),
        createSegment({ text: 'Second', start: 2, confidence: 0.9 }),
        createSegment({ text: 'um um um', start: 3, confidence: 0.4 }),
        createSegment({ text: 'Third', start: 4, confidence: 0.9 }),
      ];

      const filtered = filterHallucinations(segments);
      expect(filtered.map((s) => s.text)).toEqual(['First', 'Second', 'Third']);
    });
  });
});

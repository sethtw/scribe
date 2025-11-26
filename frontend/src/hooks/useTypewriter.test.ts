/**
 * Tests for useTypewriter Hook
 *
 * Typewriter effect creates a character-by-character reveal
 * with dynamic pacing for a more organic typing feel.
 *
 * TDD: Tests written before implementation
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { useTypewriter } from './useTypewriter';

describe('useTypewriter', () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  describe('Basic Functionality', () => {
    it('should return empty string initially for empty text', () => {
      const { result } = renderHook(() => useTypewriter(''));
      expect(result.current.displayText).toBe('');
      expect(result.current.isComplete).toBe(true);
    });

    it('should start with empty display text', () => {
      const { result } = renderHook(() => useTypewriter('Hello'));
      expect(result.current.displayText).toBe('');
      expect(result.current.isComplete).toBe(false);
    });

    it('should reveal characters over time', () => {
      const { result } = renderHook(() => useTypewriter('Hi'));

      // Initially empty
      expect(result.current.displayText).toBe('');

      // After first interval
      act(() => {
        vi.advanceTimersByTime(50);
      });
      expect(result.current.displayText).toBe('H');

      // After second interval
      act(() => {
        vi.advanceTimersByTime(50);
      });
      expect(result.current.displayText).toBe('Hi');
      expect(result.current.isComplete).toBe(true);
    });

    it('should complete when all characters revealed', () => {
      const { result } = renderHook(() => useTypewriter('AB'));

      act(() => {
        vi.advanceTimersByTime(100); // 2 characters * 50ms
      });

      expect(result.current.displayText).toBe('AB');
      expect(result.current.isComplete).toBe(true);
    });
  });

  describe('Dynamic Speed', () => {
    it('should use provided speed', () => {
      const { result } = renderHook(() => useTypewriter('AB', { speed: 100 }));

      act(() => {
        vi.advanceTimersByTime(50);
      });
      expect(result.current.displayText).toBe(''); // Still empty at 50ms

      act(() => {
        vi.advanceTimersByTime(50);
      });
      expect(result.current.displayText).toBe('A'); // First char at 100ms
    });
  });

  describe('Text Updates', () => {
    it('should catch up when text changes', () => {
      const { result, rerender } = renderHook(
        ({ text }) => useTypewriter(text),
        { initialProps: { text: 'AB' } }
      );

      // Start typing
      act(() => {
        vi.advanceTimersByTime(50);
      });
      expect(result.current.displayText).toBe('A');

      // Text updates with more content
      rerender({ text: 'ABCD' });

      // Should keep existing and continue
      expect(result.current.displayText).toBe('A');

      act(() => {
        vi.advanceTimersByTime(150); // Time for 3 more chars
      });
      expect(result.current.displayText).toBe('ABCD');
    });

    it('should handle text becoming shorter', () => {
      const { result, rerender } = renderHook(
        ({ text }) => useTypewriter(text),
        { initialProps: { text: 'Hello World' } }
      );

      // Type out half
      act(() => {
        vi.advanceTimersByTime(250); // 5 characters
      });
      expect(result.current.displayText).toBe('Hello');

      // Text becomes shorter (correction)
      rerender({ text: 'Help' });

      // Display should show new shorter text
      act(() => {
        vi.advanceTimersByTime(200);
      });
      expect(result.current.displayText).toBe('Help');
    });
  });

  describe('Enabled/Disabled', () => {
    it('should show full text immediately when disabled', () => {
      const { result } = renderHook(() =>
        useTypewriter('Hello', { enabled: false })
      );

      expect(result.current.displayText).toBe('Hello');
      expect(result.current.isComplete).toBe(true);
    });

    it('should transition when enabled changes', () => {
      const { result, rerender } = renderHook(
        ({ enabled }) => useTypewriter('Hello', { enabled }),
        { initialProps: { enabled: false } }
      );

      // Disabled - full text shown
      expect(result.current.displayText).toBe('Hello');

      // Enable typewriter
      rerender({ enabled: true });

      // Should start typing effect (resets)
      expect(result.current.displayText).toBe('');
    });
  });
});

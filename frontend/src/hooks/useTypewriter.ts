/**
 * useTypewriter Hook
 *
 * Creates a character-by-character reveal effect with dynamic pacing.
 * Used for interim segments to create an organic typing feel.
 */

import { useState, useEffect, useRef, useCallback } from 'react';

interface UseTypewriterOptions {
  /** Speed in ms per character (default: 50) */
  speed?: number;
  /** Enable/disable the effect (default: true) */
  enabled?: boolean;
}

interface UseTypewriterResult {
  /** The currently displayed text (partially or fully revealed) */
  displayText: string;
  /** Whether all characters have been revealed */
  isComplete: boolean;
}

/**
 * Hook to create a typewriter effect for text.
 *
 * @param text - The full text to reveal
 * @param options - Configuration options
 * @returns Object with displayText and isComplete status
 */
export function useTypewriter(
  text: string,
  options: UseTypewriterOptions = {}
): UseTypewriterResult {
  const { speed = 50, enabled = true } = options;

  const [charIndex, setCharIndex] = useState(0);
  const intervalRef = useRef<number | null>(null);
  const previousTextRef = useRef(text);

  // Clear interval helper
  const clearTypewriterInterval = useCallback(() => {
    if (intervalRef.current !== null) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
  }, []);

  // Handle text changes
  useEffect(() => {
    const previousText = previousTextRef.current;
    previousTextRef.current = text;

    // If text changed and we're in the middle of typing
    if (text !== previousText && enabled) {
      // If new text starts with what we've already typed, continue from there
      if (text.startsWith(previousText.substring(0, charIndex))) {
        // Keep current position, let typing continue
      } else {
        // Text changed significantly, reset to beginning
        setCharIndex(0);
      }
    }
  }, [text, charIndex, enabled]);

  // Main typewriter effect
  useEffect(() => {
    // If disabled, show full text immediately
    if (!enabled) {
      setCharIndex(text.length);
      return;
    }

    // If empty text, nothing to do
    if (!text) {
      setCharIndex(0);
      return;
    }

    // If already complete, nothing to do
    if (charIndex >= text.length) {
      clearTypewriterInterval();
      return;
    }

    // Start the typing interval
    intervalRef.current = window.setInterval(() => {
      setCharIndex((prev) => {
        const next = prev + 1;
        if (next >= text.length) {
          clearTypewriterInterval();
        }
        return next;
      });
    }, speed);

    return () => {
      clearTypewriterInterval();
    };
  }, [text, speed, enabled, charIndex, clearTypewriterInterval]);

  // Reset when enabled changes
  useEffect(() => {
    if (enabled) {
      setCharIndex(0);
    }
  }, [enabled]);

  // Calculate display text and completion status
  const displayText = enabled ? text.substring(0, charIndex) : text;
  const isComplete = !enabled || !text || charIndex >= text.length;

  return {
    displayText,
    isComplete,
  };
}

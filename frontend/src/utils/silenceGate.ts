/**
 * Silence Gate - Hallucination Prevention
 *
 * Whisper can hallucinate text during silence, producing phantom transcripts
 * like "Thank you for watching", "Subscribe", repetitive phrases, etc.
 *
 * This module filters these hallucinations before they reach the UI.
 */

import type { AlignedSegment } from '../types/transcript';

/**
 * Common hallucination patterns that Whisper produces during silence.
 * These are case-insensitive regex patterns.
 */
const GENERIC_FILLER_PATTERNS: RegExp[] = [
  // YouTube-style endings
  /thank(s)?\s+(you\s+)?for\s+watching/i,
  /thanks\s+for\s+listening/i,
  /please\s+subscribe/i,
  /subscribe\s+to/i,
  /like\s+and\s+subscribe/i,
  /don't\s+forget\s+to\s+subscribe/i,
  /hit\s+the\s+(like|subscribe|bell)/i,
  /see\s+you\s+(in\s+the\s+)?next\s+(video|episode)/i,

  // Music/silence markers (with optional spaces between symbols)
  /^\s*[♪♫\s]+\s*$/,
  /^\s*\[music\]\s*$/i,
  /^\s*\(music\)\s*$/i,
  /^\s*\[silence\]\s*$/i,
  /^\s*\(silence\)\s*$/i,
  /^\s*\[inaudible\]\s*$/i,
  /^\s*\(inaudible\)\s*$/i,
  /^\s*\[applause\]\s*$/i,
  /^\s*\(applause\)\s*$/i,

  // Standalone punctuation/symbols
  /^\s*\.+\s*$/,
  /^\s*,+\s*$/,
  /^\s*-+\s*$/,
  /^\s*\*+\s*$/,

  // Common start-of-audio hallucinations (Whisper produces these on noise/silence)
  /^to\s+run\s+my\s+game/i,
  /^i\s+immediately\s+panic/i,
  /^you\s*$/i,  // Just "you" with nothing else

  // Podcast/broadcast filler
  /^(okay|alright|so|um|uh)\s*\.?\s*$/i,
  /^(yeah|yes|no|nope)\s*\.?\s*$/i,
];

/**
 * Check for excessive sentence-level repetition.
 * Catches patterns like "I immediately panic. I immediately panic."
 */
function hasSentenceRepetition(text: string): boolean {
  const sentences = text.split(/[.!?]+/).map(s => s.trim().toLowerCase()).filter(s => s.length > 3);

  if (sentences.length < 2) return false;

  // Check for consecutive identical sentences
  for (let i = 1; i < sentences.length; i++) {
    if (sentences[i] === sentences[i - 1]) {
      return true;
    }
  }

  // Check for high ratio of duplicate sentences
  const uniqueSentences = new Set(sentences);
  if (sentences.length > 2 && uniqueSentences.size < sentences.length * 0.5) {
    return true;
  }

  return false;
}

/**
 * Minimum confidence threshold below which short segments are suspicious.
 */
const SUSPICION_CONFIDENCE_THRESHOLD = 0.7;

/**
 * Minimum confidence threshold below which any segment is suspicious.
 */
const VERY_LOW_CONFIDENCE_THRESHOLD = 0.3;

/**
 * Maximum word count to be considered "suspiciously short".
 */
const SHORT_SEGMENT_WORD_COUNT = 2;

/**
 * Check if text matches common generic filler/hallucination patterns.
 */
export function isGenericFiller(text: string): boolean {
  const trimmed = text.trim();
  if (!trimmed) return false;

  return GENERIC_FILLER_PATTERNS.some((pattern) => pattern.test(trimmed));
}

/**
 * Check if text contains excessive repetition of words/phrases.
 *
 * Detects patterns like "the the the the" or "um um um um".
 * Requires 3+ consecutive repetitions to flag.
 */
export function isRepetitivePhrase(text: string): boolean {
  if (!text.trim()) return false;

  const words = text.toLowerCase().trim().split(/\s+/);
  if (words.length < 3) return false;

  // Check for repeated single words (3+ in a row)
  let repeatCount = 1;
  for (let i = 1; i < words.length; i++) {
    if (words[i] === words[i - 1]) {
      repeatCount++;
      if (repeatCount >= 3) return true;
    } else {
      repeatCount = 1;
    }
  }

  // Check for repeated bigrams (2-word phrases repeated 3+ times)
  if (words.length >= 6) {
    const bigrams: Record<string, number> = {};
    for (let i = 0; i < words.length - 1; i++) {
      const bigram = `${words[i]} ${words[i + 1]}`;
      bigrams[bigram] = (bigrams[bigram] || 0) + 1;
      if (bigrams[bigram] >= 3) return true;
    }
  }

  return false;
}

/**
 * Check if segment is suspiciously short with low confidence.
 *
 * Very short segments (1-2 words) with low confidence are often hallucinations.
 */
export function isSuspiciouslyShort(text: string, confidence: number): boolean {
  const trimmed = text.trim();
  if (!trimmed) return true;

  const wordCount = trimmed.split(/\s+/).length;

  // Short segments need higher confidence to be trusted
  if (wordCount <= SHORT_SEGMENT_WORD_COUNT) {
    return confidence < SUSPICION_CONFIDENCE_THRESHOLD;
  }

  return false;
}

/**
 * Comprehensive hallucination check for a transcript segment.
 *
 * Returns true if the segment is likely a hallucination and should be filtered.
 */
export function isHallucination(segment: AlignedSegment): boolean {
  const { text, confidence } = segment;
  const trimmed = text.trim();

  // Empty text is always suspicious
  if (!trimmed) return true;

  // Very low confidence is always suspicious
  if (confidence < VERY_LOW_CONFIDENCE_THRESHOLD) return true;

  // Check for generic filler patterns
  if (isGenericFiller(trimmed)) return true;

  // Check for repetitive phrases (word-level)
  if (isRepetitivePhrase(trimmed)) return true;

  // Check for sentence-level repetition
  if (hasSentenceRepetition(trimmed)) return true;

  // Check for suspiciously short low-confidence segments
  if (isSuspiciouslyShort(trimmed, confidence)) return true;

  return false;
}

/**
 * Filter hallucinations from an array of segments.
 *
 * Removes segments that are likely hallucinations, preserving order.
 */
export function filterHallucinations(segments: AlignedSegment[]): AlignedSegment[] {
  return segments.filter((segment) => !isHallucination(segment));
}

/**
 * Text Deduplication Utilities
 *
 * Implements the "Anchor Heuristic" for detecting and removing
 * duplicate words at chunk boundaries in streaming transcription.
 *
 * The overlap problem: When transcription chunks arrive, the end of chunk N
 * often repeats at the start of chunk N+1. This creates stuttering like:
 * "the rogue rolls rolls for stealth"
 *
 * Solution: Find N-gram anchors at chunk boundaries and merge intelligently.
 */

// Note: diff-match-patch is available for future fuzzy matching fallback
// import DiffMatchPatch from 'diff-match-patch';

/**
 * Normalize text for comparison purposes.
 * - Converts to lowercase
 * - Trims whitespace
 * - Collapses multiple spaces into one
 */
export function normalizeForComparison(text: string): string {
  return text.toLowerCase().trim().replace(/\s+/g, ' ');
}

/**
 * Split text into word tokens.
 * Preserves punctuation attached to words.
 */
export function tokenize(text: string): string[] {
  const normalized = text.trim();
  if (!normalized) return [];
  return normalized.split(/\s+/);
}

/**
 * Find the overlap anchor point between confirmed and incoming text.
 *
 * Uses N-gram matching to find where the end of confirmed text
 * overlaps with the start of incoming text.
 *
 * @param confirmed - The already-confirmed transcript text
 * @param incoming - The new incoming text that may overlap
 * @returns Index in incoming tokens where non-overlapping content starts,
 *          or -1 if no overlap found
 */
export function findOverlapAnchor(confirmed: string, incoming: string): number {
  if (!confirmed || !incoming) return -1;

  const confirmedNorm = normalizeForComparison(confirmed);
  const incomingNorm = normalizeForComparison(incoming);

  const confirmedTokens = tokenize(confirmedNorm);
  const incomingTokens = tokenize(incomingNorm);

  if (confirmedTokens.length === 0 || incomingTokens.length === 0) return -1;

  // Try to find overlap starting from the end of confirmed text
  // Check N-grams of decreasing size (max 5 words for efficiency)
  const maxNgramSize = Math.min(5, confirmedTokens.length, incomingTokens.length);

  for (let ngramSize = maxNgramSize; ngramSize >= 1; ngramSize--) {
    // Get the last N words of confirmed text
    const confirmedSuffix = confirmedTokens.slice(-ngramSize);

    // Check if incoming starts with these N words
    const incomingPrefix = incomingTokens.slice(0, ngramSize);

    // Compare tokens (strip punctuation for comparison)
    const stripPunctuation = (word: string) => word.replace(/[.,!?;:'"]/g, '');

    const suffixClean = confirmedSuffix.map(stripPunctuation);
    const prefixClean = incomingPrefix.map(stripPunctuation);

    if (suffixClean.join(' ') === prefixClean.join(' ')) {
      // Found overlap! Return 0 to indicate overlap starts at beginning of incoming
      return 0;
    }
  }

  return -1;
}

/**
 * Merge incoming text with confirmed text, removing duplicates.
 *
 * Uses the Anchor Heuristic:
 * 1. Find overlap between end of confirmed and start of incoming
 * 2. Remove the overlapping portion from incoming
 * 3. Append the non-overlapping portion
 *
 * @param confirmed - The already-confirmed transcript text
 * @param incoming - The new incoming text that may overlap
 * @returns Merged text with duplicates removed
 */
export function mergeWithDeduplication(confirmed: string, incoming: string): string {
  if (!confirmed) return incoming;
  if (!incoming) return confirmed;

  const confirmedNorm = normalizeForComparison(confirmed);
  const incomingNorm = normalizeForComparison(incoming);

  const confirmedTokens = tokenize(confirmedNorm);
  const incomingTokens = tokenize(incoming.trim()); // Keep original case for incoming

  if (confirmedTokens.length === 0) return incoming;
  if (incomingTokens.length === 0) return confirmed;

  // Try to find overlap starting from the end of confirmed text
  const maxNgramSize = Math.min(5, confirmedTokens.length, incomingTokens.length);

  for (let ngramSize = maxNgramSize; ngramSize >= 1; ngramSize--) {
    // Get the last N words of confirmed text (normalized)
    const confirmedSuffix = confirmedTokens.slice(-ngramSize);

    // Get the first N words of incoming text (normalized for comparison)
    const incomingPrefixNorm = tokenize(incomingNorm).slice(0, ngramSize);

    // Compare tokens (strip punctuation for comparison)
    const stripPunctuation = (word: string) => word.replace(/[.,!?;:'"]/g, '');

    const suffixClean = confirmedSuffix.map(stripPunctuation);
    const prefixClean = incomingPrefixNorm.map(stripPunctuation);

    if (suffixClean.join(' ') === prefixClean.join(' ')) {
      // Found overlap! Remove overlapping tokens from incoming
      const nonOverlappingTokens = incomingTokens.slice(ngramSize);

      if (nonOverlappingTokens.length === 0) {
        // Incoming is completely contained in confirmed
        return confirmed;
      }

      // Append non-overlapping portion to confirmed
      return confirmed + ' ' + nonOverlappingTokens.join(' ');
    }
  }

  // No overlap found, simply append
  return confirmed + ' ' + incoming;
}

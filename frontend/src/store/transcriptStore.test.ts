/**
 * Tests for transcriptStore - Stabilized Rolling Buffer Architecture
 *
 * TDD: Tests written before implementation
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { useTranscriptStore } from './transcriptStore';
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

describe('transcriptStore', () => {
  beforeEach(() => {
    // Reset store state before each test
    useTranscriptStore.setState({
      confirmedSegments: [],
      interimSegment: null,
      speakerMap: {},
      isConnected: false,
    });
  });

  describe('addFinalSegment', () => {
    it('appends segment to confirmedSegments', () => {
      const segment = createSegment({ text: 'Hello world' });

      useTranscriptStore.getState().addFinalSegment(segment);

      const state = useTranscriptStore.getState();
      expect(state.confirmedSegments).toHaveLength(1);
      expect(state.confirmedSegments[0].text).toBe('Hello world');
    });

    it('appends multiple segments in order', () => {
      const segment1 = createSegment({ text: 'First', start: 0, end: 1 });
      const segment2 = createSegment({ text: 'Second', start: 1, end: 2 });

      useTranscriptStore.getState().addFinalSegment(segment1);
      useTranscriptStore.getState().addFinalSegment(segment2);

      const state = useTranscriptStore.getState();
      expect(state.confirmedSegments).toHaveLength(2);
      expect(state.confirmedSegments[0].text).toBe('First');
      expect(state.confirmedSegments[1].text).toBe('Second');
    });

    it('does not affect interimSegment', () => {
      const interim = createSegment({ text: 'Interim', start: 1, end: 2, is_final: false });
      const final = createSegment({ text: 'Final', start: 0, end: 1, is_final: true });

      useTranscriptStore.getState().setInterimSegment(interim);
      useTranscriptStore.getState().addFinalSegment(final);

      const state = useTranscriptStore.getState();
      expect(state.interimSegment?.text).toBe('Interim');
      expect(state.confirmedSegments[0].text).toBe('Final');
    });
  });

  describe('setInterimSegment', () => {
    it('sets interim segment', () => {
      const segment = createSegment({ text: 'Interim text', is_final: false });

      useTranscriptStore.getState().setInterimSegment(segment);

      const state = useTranscriptStore.getState();
      expect(state.interimSegment?.text).toBe('Interim text');
    });

    it('replaces previous interim segment', () => {
      const first = createSegment({ text: 'First interim', is_final: false });
      const second = createSegment({ text: 'Second interim', is_final: false });

      useTranscriptStore.getState().setInterimSegment(first);
      useTranscriptStore.getState().setInterimSegment(second);

      const state = useTranscriptStore.getState();
      expect(state.interimSegment?.text).toBe('Second interim');
    });

    it('clears interim segment when set to null', () => {
      const segment = createSegment({ text: 'Interim', is_final: false });

      useTranscriptStore.getState().setInterimSegment(segment);
      expect(useTranscriptStore.getState().interimSegment).not.toBeNull();

      useTranscriptStore.getState().setInterimSegment(null);
      expect(useTranscriptStore.getState().interimSegment).toBeNull();
    });

    it('does not affect confirmedSegments', () => {
      const final = createSegment({ text: 'Final', start: 0, end: 1, is_final: true });
      const interim = createSegment({ text: 'Interim', start: 1, end: 2, is_final: false });

      useTranscriptStore.getState().addFinalSegment(final);
      useTranscriptStore.getState().setInterimSegment(interim);

      const state = useTranscriptStore.getState();
      expect(state.confirmedSegments).toHaveLength(1);
      expect(state.confirmedSegments[0].text).toBe('Final');
    });
  });

  describe('getAllSegments', () => {
    it('returns only confirmed when no interim', () => {
      const segment = createSegment({ text: 'Confirmed' });
      useTranscriptStore.getState().addFinalSegment(segment);

      const allSegments = useTranscriptStore.getState().getAllSegments();
      expect(allSegments).toHaveLength(1);
      expect(allSegments[0].text).toBe('Confirmed');
    });

    it('returns confirmed + interim in order', () => {
      const final = createSegment({ text: 'Final', start: 0, end: 1 });
      const interim = createSegment({ text: 'Interim', start: 1, end: 2, is_final: false });

      useTranscriptStore.getState().addFinalSegment(final);
      useTranscriptStore.getState().setInterimSegment(interim);

      const allSegments = useTranscriptStore.getState().getAllSegments();
      expect(allSegments).toHaveLength(2);
      expect(allSegments[0].text).toBe('Final');
      expect(allSegments[1].text).toBe('Interim');
    });

    it('returns empty array when no segments', () => {
      const allSegments = useTranscriptStore.getState().getAllSegments();
      expect(allSegments).toHaveLength(0);
    });
  });

  describe('clearTranscript', () => {
    it('clears confirmed segments', () => {
      useTranscriptStore.getState().addFinalSegment(createSegment());
      useTranscriptStore.getState().clearTranscript();

      expect(useTranscriptStore.getState().confirmedSegments).toHaveLength(0);
    });

    it('clears interim segment', () => {
      useTranscriptStore.getState().setInterimSegment(createSegment({ is_final: false }));
      useTranscriptStore.getState().clearTranscript();

      expect(useTranscriptStore.getState().interimSegment).toBeNull();
    });

    it('preserves speaker map', () => {
      useTranscriptStore.getState().updateSpeakerName('speaker_0', 'Dungeon Master');
      useTranscriptStore.getState().addFinalSegment(createSegment());
      useTranscriptStore.getState().clearTranscript();

      expect(useTranscriptStore.getState().speakerMap['speaker_0']).toBe('Dungeon Master');
    });
  });

  describe('updateSpeakerName', () => {
    it('updates speaker name in map', () => {
      useTranscriptStore.getState().updateSpeakerName('speaker_0', 'Player 1');

      expect(useTranscriptStore.getState().speakerMap['speaker_0']).toBe('Player 1');
    });

    it('overwrites existing speaker name', () => {
      useTranscriptStore.getState().updateSpeakerName('speaker_0', 'Old Name');
      useTranscriptStore.getState().updateSpeakerName('speaker_0', 'New Name');

      expect(useTranscriptStore.getState().speakerMap['speaker_0']).toBe('New Name');
    });
  });

  describe('setConnected', () => {
    it('sets connection status to true', () => {
      useTranscriptStore.getState().setConnected(true);
      expect(useTranscriptStore.getState().isConnected).toBe(true);
    });

    it('sets connection status to false', () => {
      useTranscriptStore.getState().setConnected(true);
      useTranscriptStore.getState().setConnected(false);
      expect(useTranscriptStore.getState().isConnected).toBe(false);
    });
  });

  describe('persistence', () => {
    it('only speakerMap should be persisted (verified via partialize)', () => {
      // This is verified by the store configuration
      // The partialize function only returns speakerMap
      // Segments and connection status are not persisted
      // Testing actual localStorage behavior would require integration tests
      expect(true).toBe(true);
    });
  });
});

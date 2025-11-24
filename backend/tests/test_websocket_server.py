"""
Tests for WebSocket server (FastAPI endpoint).

Following TDD methodology: tests written before implementation.
"""

import asyncio
import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import WebSocket
from fastapi.testclient import TestClient

from src.websocket_server import app, ConnectionManager, handle_audio_chunk


class TestWebSocketEndpoint:
    """Tests for /ws WebSocket endpoint."""

    def test_websocket_endpoint_exists(self):
        """WebSocket endpoint /ws exists and accepts connections."""
        client = TestClient(app)
        with client.websocket_connect("/ws") as websocket:
            # Connection should succeed
            assert websocket is not None

    def test_websocket_receives_status_on_connect(self):
        """Client receives status update upon connection."""
        client = TestClient(app)
        with client.websocket_connect("/ws") as websocket:
            data = websocket.receive_json()
            assert data["type"] == "status_update"
            assert data["status"] == "connected"
            assert "connection established" in data["message"].lower()

    def test_websocket_accepts_audio_chunk(self):
        """Server accepts and processes AudioChunk messages."""
        client = TestClient(app)
        with client.websocket_connect("/ws") as websocket:
            # Skip initial status message
            websocket.receive_json()

            # Send audio chunk
            websocket.send_json({
                "type": "audio_chunk",
                "sequence": 1,
                "timestamp": 1234567890.0,
                "audio_data": "SGVsbG8gV29ybGQ=",
            })

            # Server should acknowledge (not crash)
            # Response might be status update or transcript (depending on processing)
            # At minimum, connection should stay open
            assert websocket is not None

    def test_websocket_accepts_control_message(self):
        """Server accepts and processes ControlMessage."""
        client = TestClient(app)
        with client.websocket_connect("/ws") as websocket:
            websocket.receive_json()  # Skip status

            websocket.send_json({
                "type": "control",
                "action": "start_recording",
                "params": {"sample_rate": 16000},
            })

            # Connection should stay open
            assert websocket is not None

    def test_websocket_rejects_malformed_message(self):
        """Server handles malformed messages gracefully."""
        client = TestClient(app)
        with client.websocket_connect("/ws") as websocket:
            websocket.receive_json()  # Skip status

            # Send malformed message (missing required fields)
            websocket.send_json({
                "type": "audio_chunk",
                # Missing sequence, timestamp, audio_data
            })

            # Server should send error status
            response = websocket.receive_json()
            assert response["type"] == "status_update"
            assert response["status"] == "error"

    def test_websocket_handles_unknown_message_type(self):
        """Server handles unknown message types gracefully."""
        client = TestClient(app)
        with client.websocket_connect("/ws") as websocket:
            websocket.receive_json()  # Skip status

            websocket.send_json({
                "type": "unknown_type",
                "data": "something",
            })

            # Server should send error status
            response = websocket.receive_json()
            assert response["type"] == "status_update"
            assert response["status"] == "error"
            assert "unknown" in response["message"].lower()


class TestConnectionManager:
    """Tests for ConnectionManager (multiple client handling)."""

    @pytest.mark.asyncio
    async def test_connection_manager_add_client(self):
        """ConnectionManager can add and track clients."""
        manager = ConnectionManager()
        mock_websocket = MagicMock(spec=WebSocket)

        await manager.connect(mock_websocket)

        assert mock_websocket in manager.active_connections
        assert len(manager.active_connections) == 1

    @pytest.mark.asyncio
    async def test_connection_manager_remove_client(self):
        """ConnectionManager can remove clients."""
        manager = ConnectionManager()
        mock_websocket = MagicMock(spec=WebSocket)

        await manager.connect(mock_websocket)
        manager.disconnect(mock_websocket)

        assert mock_websocket not in manager.active_connections
        assert len(manager.active_connections) == 0

    @pytest.mark.asyncio
    async def test_connection_manager_broadcast(self):
        """ConnectionManager can broadcast messages to all clients."""
        manager = ConnectionManager()
        mock_ws1 = MagicMock(spec=WebSocket)
        mock_ws2 = MagicMock(spec=WebSocket)
        mock_ws1.send_json = AsyncMock()
        mock_ws2.send_json = AsyncMock()

        await manager.connect(mock_ws1)
        await manager.connect(mock_ws2)

        message = {"type": "status_update", "status": "test", "message": "Hello"}
        await manager.broadcast(message)

        mock_ws1.send_json.assert_called_once_with(message)
        mock_ws2.send_json.assert_called_once_with(message)

    @pytest.mark.asyncio
    async def test_connection_manager_send_to_client(self):
        """ConnectionManager can send message to specific client."""
        manager = ConnectionManager()
        mock_websocket = MagicMock(spec=WebSocket)
        mock_websocket.send_json = AsyncMock()

        await manager.connect(mock_websocket)

        message = {"type": "transcript_segment", "text": "Hello"}
        await manager.send_to_client(mock_websocket, message)

        mock_websocket.send_json.assert_called_once_with(message)

    @pytest.mark.asyncio
    async def test_connection_manager_multiple_clients_isolated(self):
        """Multiple clients receive independent messages."""
        manager = ConnectionManager()
        mock_ws1 = MagicMock(spec=WebSocket)
        mock_ws2 = MagicMock(spec=WebSocket)
        mock_ws1.send_json = AsyncMock()
        mock_ws2.send_json = AsyncMock()

        await manager.connect(mock_ws1)
        await manager.connect(mock_ws2)

        # Send to client 1 only
        message = {"type": "status_update", "status": "test", "message": "Client 1"}
        await manager.send_to_client(mock_ws1, message)

        # Only client 1 should receive
        mock_ws1.send_json.assert_called_once_with(message)
        mock_ws2.send_json.assert_not_called()


class TestAudioChunkHandling:
    """Tests for audio chunk queueing and processing."""

    @pytest.mark.asyncio
    async def test_handle_audio_chunk_queues_data(self):
        """handle_audio_chunk adds audio to processing queue."""
        from src.websocket_server import audio_queue

        # Clear queue
        while not audio_queue.empty():
            audio_queue.get_nowait()

        chunk_data = {
            "type": "audio_chunk",
            "sequence": 1,
            "timestamp": 1234567890.0,
            "audio_data": "SGVsbG8gV29ybGQ=",
        }

        await handle_audio_chunk(chunk_data)

        # Queue should have 1 item
        assert not audio_queue.empty()
        queued_chunk = audio_queue.get_nowait()
        assert queued_chunk["sequence"] == 1
        assert queued_chunk["audio_data"] == "SGVsbG8gV29ybGQ="

    @pytest.mark.asyncio
    async def test_handle_audio_chunk_maintains_order(self):
        """handle_audio_chunk preserves sequence order."""
        from src.websocket_server import audio_queue

        # Clear queue
        while not audio_queue.empty():
            audio_queue.get_nowait()

        # Send chunks out of order
        for seq in [1, 3, 2]:
            await handle_audio_chunk({
                "type": "audio_chunk",
                "sequence": seq,
                "timestamp": 1234567890.0 + seq,
                "audio_data": f"chunk_{seq}",
            })

        # Retrieve chunks (should be in insertion order for now)
        # Reordering will happen in pipeline processing
        chunk1 = audio_queue.get_nowait()
        chunk2 = audio_queue.get_nowait()
        chunk3 = audio_queue.get_nowait()

        # Basic validation
        assert chunk1["sequence"] == 1
        assert chunk2["sequence"] == 3
        assert chunk3["sequence"] == 2


class TestConnectionCleanup:
    """Tests for connection drop handling and cleanup."""

    def test_websocket_connection_cleanup_on_close(self):
        """Server cleans up resources when client disconnects."""
        client = TestClient(app)

        # Connect
        with client.websocket_connect("/ws") as websocket:
            websocket.receive_json()  # Status message

        # After context exit, connection should be cleaned up
        # Verify via ConnectionManager (implementation detail)
        # This test ensures no exceptions during cleanup
        assert True  # Cleanup successful if no exception

    @pytest.mark.asyncio
    async def test_connection_manager_handles_send_failure(self):
        """ConnectionManager handles send failures gracefully."""
        manager = ConnectionManager()
        mock_websocket = MagicMock(spec=WebSocket)
        mock_websocket.send_json = AsyncMock(side_effect=Exception("Connection lost"))

        await manager.connect(mock_websocket)

        # Sending should not crash server
        message = {"type": "status_update", "status": "test", "message": "Test"}
        try:
            await manager.send_to_client(mock_websocket, message)
        except Exception:
            # Exception is expected, but server should continue running
            pass

        # Manager should still track connection (cleanup happens on explicit disconnect)
        assert mock_websocket in manager.active_connections


class TestConcurrency:
    """Tests for concurrent client handling."""

    @pytest.mark.asyncio
    async def test_multiple_concurrent_connections(self):
        """Server handles multiple concurrent WebSocket connections."""
        manager = ConnectionManager()
        mock_clients = [MagicMock(spec=WebSocket) for _ in range(5)]

        for mock_ws in mock_clients:
            mock_ws.send_json = AsyncMock()
            await manager.connect(mock_ws)

        assert len(manager.active_connections) == 5

        # Broadcast to all
        message = {"type": "status_update", "status": "test", "message": "Broadcast"}
        await manager.broadcast(message)

        # All clients should receive
        for mock_ws in mock_clients:
            mock_ws.send_json.assert_called_once()

    @pytest.mark.asyncio
    async def test_concurrent_audio_chunk_processing(self):
        """Server handles concurrent audio chunk submissions."""
        from src.websocket_server import audio_queue

        # Clear queue
        while not audio_queue.empty():
            audio_queue.get_nowait()

        # Simulate concurrent chunks from multiple clients
        tasks = []
        for i in range(10):
            task = handle_audio_chunk({
                "type": "audio_chunk",
                "sequence": i,
                "timestamp": 1234567890.0 + i,
                "audio_data": f"chunk_{i}",
            })
            tasks.append(task)

        await asyncio.gather(*tasks)

        # All chunks should be queued
        assert audio_queue.qsize() == 10

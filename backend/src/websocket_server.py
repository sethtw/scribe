"""
WebSocket server for Session Scribe.

FastAPI WebSocket endpoint that:
- Receives audio chunks from frontend
- Queues audio for processing
- Sends transcript segments back to clients
- Handles multiple concurrent connections
- Accepts pipeline configuration updates from frontend
"""

from __future__ import annotations

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from queue import Queue, Empty
from typing import Any, AsyncGenerator

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

import time

from .websocket_types import (
    AudioChunk,
    ControlMessage,
    ConfigurationMessage,
    StatusUpdate,
    TranscriptSegment,
    ConfigurationAck,
    TelemetryUpdate,
    parse_client_message,
)
from .batch_api import router as batch_router
from .pipeline import InferencePipeline
from .types import PipelineConfig

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Lifespan context manager for FastAPI.

    Manages startup and shutdown tasks for the WebSocket server.
    """
    # Startup: Launch background tasks
    logger.info("Starting audio processor background task...")
    audio_task = asyncio.create_task(audio_processor_task())

    logger.info("Starting telemetry broadcast background task...")
    telemetry_task = asyncio.create_task(telemetry_broadcast_task())

    yield

    # Shutdown: Cancel background tasks
    logger.info("Shutting down background tasks...")
    audio_task.cancel()
    telemetry_task.cancel()
    try:
        await audio_task
    except asyncio.CancelledError:
        pass
    try:
        await telemetry_task
    except asyncio.CancelledError:
        pass


# FastAPI app with lifespan
app = FastAPI(title="Session Scribe WebSocket Server", lifespan=lifespan)

# CORS middleware (allow frontend to connect from different origin)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register batch transcription API routes
app.include_router(batch_router)

# Global audio queue (thread-safe queue for audio chunks)
audio_queue: Queue[dict[str, Any]] = Queue(maxsize=100)

# Global pipeline instance (initialized on startup)
pipeline: InferencePipeline | None = None


class ConnectionManager:
    """
    Manages multiple WebSocket connections.

    Tracks active connections and provides methods for sending messages
    to individual clients or broadcasting to all clients.
    """

    def __init__(self) -> None:
        """Initialize connection manager with empty connection list."""
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket, reset_pipeline: bool = False) -> None:
        """
        Accept and track a new WebSocket connection.

        Args:
            websocket: FastAPI WebSocket instance
            reset_pipeline: Whether to reset the pipeline state (for new sessions)
        """
        # Reset pipeline when first client connects (new session)
        if len(self.active_connections) == 0 and reset_pipeline:
            global pipeline
            if pipeline:
                logger.info("First client connecting - resetting pipeline for fresh session")
                pipeline.reset()

        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Active connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket) -> None:
        """
        Remove a WebSocket connection from tracking.

        Args:
            websocket: FastAPI WebSocket instance
        """
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Active connections: {len(self.active_connections)}")

    async def send_to_client(self, websocket: WebSocket, message: dict[str, Any]) -> None:
        """
        Send message to a specific client.

        Args:
            websocket: Target client WebSocket
            message: Message dictionary (will be JSON-serialized)
        """
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending to client: {e}")
            # Don't remove from active_connections here; let disconnect() handle it

    async def broadcast(self, message: dict[str, Any]) -> None:
        """
        Send message to all connected clients.

        Args:
            message: Message dictionary (will be JSON-serialized)
        """
        for connection in self.active_connections:
            await self.send_to_client(connection, message)


# Global connection manager
manager = ConnectionManager()


async def handle_audio_chunk(chunk_data: dict[str, Any]) -> None:
    """
    Process incoming audio chunk.

    Adds audio chunk to processing queue. The queue is consumed by
    the pipeline processor (implemented in Step 3).

    Args:
        chunk_data: Audio chunk dictionary with sequence, timestamp, audio_data
    """
    try:
        # Add to queue for processing
        if audio_queue.full():
            logger.warning("Audio queue full, dropping oldest chunk")
            audio_queue.get_nowait()  # Drop oldest

        audio_queue.put_nowait(chunk_data)
        logger.debug(f"Queued audio chunk {chunk_data.get('sequence')}")

    except Exception as e:
        logger.error(f"Error handling audio chunk: {e}")


async def handle_control_message(control_data: dict[str, Any]) -> None:
    """
    Process incoming control message.

    Handles session control commands (start/stop recording, config changes).

    Args:
        control_data: Control message dictionary with action and params
    """
    action = control_data.get("action")
    params = control_data.get("params", {})

    logger.info(f"Control message: {action} with params {params}")

    global pipeline

    if action == "start_recording":
        logger.info("Starting recording session - resetting pipeline state")
        if pipeline:
            pipeline.reset()
    elif action == "stop_recording":
        logger.info("Stopping recording session")
    else:
        logger.warning(f"Unknown control action: {action}")


async def handle_configuration_message(
    config_data: dict[str, Any], websocket: WebSocket
) -> None:
    """
    Process incoming pipeline configuration message.

    Applies configuration to the pipeline and sends acknowledgment to client.

    Args:
        config_data: Configuration message dictionary with config and apply_immediately
        websocket: WebSocket to send acknowledgment to
    """
    global pipeline

    config_dict = config_data.get("config", {})
    apply_immediately = config_data.get("apply_immediately", True)

    logger.info(f"Configuration message received: {config_dict}")

    if pipeline is None:
        # Pipeline not initialized yet
        ack = ConfigurationAck(
            type="configuration_ack",
            success=False,
            message="Pipeline not initialized yet",
            config={},
        )
        await websocket.send_json(ack.to_dict())
        return

    try:
        # Validate and create PipelineConfig
        pipeline_config = PipelineConfig.from_dict(config_dict)

        if apply_immediately:
            # Apply configuration to pipeline
            pipeline.configure(pipeline_config)
            logger.info("Pipeline configuration applied successfully")

            # Send acknowledgment with applied config
            ack = ConfigurationAck(
                type="configuration_ack",
                success=True,
                message="Configuration applied successfully",
                config=pipeline_config.to_dict(),
            )
        else:
            # Config will be applied on next recording start
            logger.info("Configuration received (will apply on next recording start)")
            ack = ConfigurationAck(
                type="configuration_ack",
                success=True,
                message="Configuration received (pending)",
                config=pipeline_config.to_dict(),
            )

        await websocket.send_json(ack.to_dict())

    except ValueError as e:
        # Invalid configuration values
        logger.error(f"Invalid configuration: {e}")
        ack = ConfigurationAck(
            type="configuration_ack",
            success=False,
            message=f"Invalid configuration: {str(e)}",
            config=config_dict,
        )
        await websocket.send_json(ack.to_dict())

    except Exception as e:
        # Unexpected error
        logger.error(f"Error applying configuration: {e}")
        ack = ConfigurationAck(
            type="configuration_ack",
            success=False,
            message=f"Error: {str(e)}",
            config=config_dict,
        )
        await websocket.send_json(ack.to_dict())


async def audio_processor_task() -> None:
    """
    Background task that consumes audio queue and processes chunks.

    Runs continuously, processing audio chunks from the queue and
    broadcasting transcript segments to all connected clients.
    """
    global pipeline

    logger.info("Audio processor task started")

    # Initialize pipeline
    try:
        pipeline = InferencePipeline(enable_vad=True, enable_diarization=True)
        logger.info("Pipeline initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize pipeline: {e}")
        return

    # Process audio chunks continuously
    while True:
        try:
            # Get audio chunk from queue (non-blocking with timeout)
            try:
                chunk_data = audio_queue.get(timeout=0.1)
            except Empty:
                # No audio available, continue loop
                await asyncio.sleep(0.01)
                continue

            # Extract audio data (base64-encoded)
            audio_data = chunk_data.get("audio_data")
            if not audio_data:
                logger.warning("Received chunk without audio_data")
                continue

            # Process audio chunk through pipeline
            try:
                aligned_segments = pipeline.process_audio_stream(
                    audio_data,
                    encoding="base64",
                    initial_prompt="Dungeons and Dragons gameplay session with fantasy character names and spells",
                )

                # Broadcast transcript segments to all clients
                for segment in aligned_segments:
                    transcript_msg = TranscriptSegment(
                        type="transcript_segment",
                        text=segment.text,
                        speaker_id=segment.speaker_id,
                        start_time=segment.start,
                        end_time=segment.end,
                        confidence=segment.confidence,
                        is_final=segment.is_final,  # Pass through from pipeline
                    )

                    await manager.broadcast(transcript_msg.to_dict())
                    status = "final" if segment.is_final else "interim"
                    logger.info(
                        f"Broadcasted [{status}]: [{segment.speaker_id}] {segment.text[:50]}..."
                    )

            except Exception as e:
                logger.error(f"Pipeline processing error: {e}")
                # Send error status to clients
                error_status = StatusUpdate(
                    type="status_update",
                    status="error",
                    message=f"Transcription error: {str(e)}",
                )
                await manager.broadcast(error_status.to_dict())

        except Exception as e:
            logger.error(f"Error in audio processor task: {e}")
            await asyncio.sleep(1)  # Brief pause before retry


async def telemetry_broadcast_task(interval_seconds: float = 5.0) -> None:
    """
    Background task that periodically broadcasts telemetry to connected clients.

    Sends TelemetryUpdate messages containing performance metrics summary
    and recent stage breakdowns for real-time monitoring.

    Args:
        interval_seconds: How often to broadcast telemetry (default 5s)
    """
    global pipeline

    logger.info(f"Telemetry broadcast task started (interval: {interval_seconds}s)")

    while True:
        try:
            await asyncio.sleep(interval_seconds)

            # Only broadcast if pipeline is initialized and clients are connected
            if pipeline is None or len(manager.active_connections) == 0:
                continue

            # Get telemetry summary from pipeline
            summary = pipeline.get_telemetry()

            # Get recent chunk metrics for stage breakdown
            recent_chunks = pipeline.get_recent_telemetry(n=5)
            recent_stages = []
            for chunk in recent_chunks:
                stages = [stage.to_dict() for stage in chunk.stages]
                recent_stages.append(stages)

            # Create telemetry update message
            telemetry_msg = TelemetryUpdate(
                type="telemetry_update",
                timestamp=time.time(),
                summary=summary.to_dict(),
                recent_stages=recent_stages,
            )

            # Broadcast to all connected clients
            await manager.broadcast(telemetry_msg.to_dict())
            logger.debug(
                f"Telemetry broadcast: RTF={summary.real_time_factor:.2f}, "
                f"chunks={summary.chunks_processed}"
            )

        except asyncio.CancelledError:
            logger.info("Telemetry broadcast task cancelled")
            raise
        except Exception as e:
            logger.error(f"Error in telemetry broadcast task: {e}")
            await asyncio.sleep(1)  # Brief pause before retry


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for real-time transcription.

    Protocol:
    - Client connects
    - Server sends StatusUpdate("connected")
    - Client sends AudioChunk messages
    - Server sends TranscriptSegment messages
    - Either side can close connection

    Args:
        websocket: FastAPI WebSocket instance
    """
    await manager.connect(websocket, reset_pipeline=True)

    try:
        # Send connection confirmation
        status = StatusUpdate(
            type="status_update",
            status="connected",
            message="WebSocket connection established",
        )
        await websocket.send_json(status.to_dict())

        # Main message loop
        while True:
            # Receive message from client
            data = await websocket.receive_text()

            try:
                # Parse client message
                message = parse_client_message(data)

                # Handle based on message type
                if isinstance(message, AudioChunk):
                    await handle_audio_chunk(message.to_dict())

                elif isinstance(message, ControlMessage):
                    await handle_control_message(message.to_dict())

                elif isinstance(message, ConfigurationMessage):
                    await handle_configuration_message(message.to_dict(), websocket)

                else:
                    logger.warning(f"Unexpected message type: {type(message)}")

            except ValueError as e:
                # Malformed message or unknown type
                logger.error(f"Message parsing error: {e}")
                error_status = StatusUpdate(
                    type="status_update",
                    status="error",
                    message=f"Invalid message: {str(e)}",
                )
                await websocket.send_json(error_status.to_dict())

            except json.JSONDecodeError as e:
                # Invalid JSON
                logger.error(f"JSON decode error: {e}")
                error_status = StatusUpdate(
                    type="status_update",
                    status="error",
                    message="Invalid JSON format",
                )
                await websocket.send_json(error_status.to_dict())

            except KeyError as e:
                # Missing required field
                logger.error(f"Missing required field: {e}")
                error_status = StatusUpdate(
                    type="status_update",
                    status="error",
                    message=f"Missing required field: {str(e)}",
                )
                await websocket.send_json(error_status.to_dict())

    except WebSocketDisconnect:
        logger.info("Client disconnected (WebSocketDisconnect)")
        manager.disconnect(websocket)

    except Exception as e:
        logger.error(f"Unexpected error in WebSocket endpoint: {e}")
        manager.disconnect(websocket)
        try:
            error_status = StatusUpdate(
                type="status_update",
                status="error",
                message=f"Server error: {str(e)}",
            )
            await websocket.send_json(error_status.to_dict())
        except:
            pass  # Connection already closed


@app.get("/")
async def root() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "running", "message": "Session Scribe WebSocket Server"}


@app.get("/health")
async def health() -> dict[str, Any]:
    """
    Health check endpoint with connection stats and telemetry.

    Returns:
        Dictionary with server status, connections, and telemetry summary
    """
    response = {
        "status": "healthy",
        "active_connections": len(manager.active_connections),
        "audio_queue_size": audio_queue.qsize(),
    }

    # Include telemetry if pipeline is initialized
    if pipeline is not None:
        summary = pipeline.get_telemetry()
        response["telemetry"] = {
            "chunks_processed": summary.chunks_processed,
            "real_time_factor": summary.real_time_factor,
            "avg_processing_ms": summary.avg_processing_ms,
            "avg_queue_wait_ms": summary.avg_queue_wait_ms,
            "error_count": summary.error_count,
        }

    return response


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")

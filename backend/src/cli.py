"""Command-line interface for Session Scribe backend.

Provides commands for transcription, benchmarking, and model info.
"""

import argparse
import json
import logging
import sys
from pathlib import Path

from src.config import Config
from src.pipeline import InferencePipeline


def setup_logging(verbose: bool = False) -> None:
    """Configure logging for CLI.

    Args:
        verbose: If True, enable DEBUG logging
    """
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%H:%M:%S",
    )


def cmd_transcribe(args: argparse.Namespace) -> int:
    """Transcribe audio file command.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 = success, 1 = error)
    """
    logger = logging.getLogger(__name__)

    try:
        # Initialize configuration
        Config.initialize(force_cpu=args.cpu)

        # Load initial prompt from file if provided
        initial_prompt = ""
        if args.prompt_file:
            prompt_path = Path(args.prompt_file)
            if prompt_path.exists():
                initial_prompt = prompt_path.read_text().strip()
                logger.info(f"Loaded prompt from {args.prompt_file}")
            else:
                logger.warning(f"Prompt file not found: {args.prompt_file}")
        elif args.prompt:
            initial_prompt = args.prompt

        # Create pipeline
        pipeline = InferencePipeline(
            enable_vad=not args.no_vad,
            enable_diarization=not args.no_diarization,
        )

        # Print model info
        if args.verbose:
            model_info = pipeline.get_model_info()
            logger.info(f"Model configuration: {json.dumps(model_info, indent=2)}")

        # Process audio
        logger.info(f"Processing: {args.audio_file}")
        aligned_segments = pipeline.process_audio_file(
            args.audio_file,
            initial_prompt=initial_prompt,
            merge_segments=not args.no_merge,
        )

        # Prepare output
        output_data = {
            "file": str(args.audio_file),
            "segments": [seg.to_dict() for seg in aligned_segments],
            "model_info": pipeline.get_model_info(),
        }

        # Write output
        if args.output:
            output_path = Path(args.output)
            output_path.write_text(json.dumps(output_data, indent=2))
            logger.info(f"Results saved to: {args.output}")
        else:
            # Print to stdout
            if args.format == "json":
                print(json.dumps(output_data, indent=2))
            else:  # text format
                print(f"\n{'='*60}")
                print(f"Transcript: {args.audio_file}")
                print(f"{'='*60}\n")
                for seg in aligned_segments:
                    speaker = seg.speaker_id
                    timestamp = f"[{seg.start:.2f}s - {seg.end:.2f}s]"
                    overlap_flag = " [OVERLAP]" if seg.is_overlap else ""
                    print(f"{timestamp} {speaker}{overlap_flag}:")
                    print(f"  {seg.text}\n")

        return 0

    except Exception as e:
        logger.error(f"Transcription failed: {e}", exc_info=args.verbose)
        return 1


def cmd_benchmark(args: argparse.Namespace) -> int:
    """Benchmark model performance command.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code
    """
    logger = logging.getLogger(__name__)

    try:
        import time

        Config.initialize(force_cpu=args.cpu)
        pipeline = InferencePipeline()

        logger.info("Running benchmark...")
        logger.info(f"Audio file: {args.audio_file}")

        # Process file and measure time
        start_time = time.time()
        segments = pipeline.process_audio_file(args.audio_file)
        elapsed = time.time() - start_time

        # Calculate metrics
        audio_duration = segments[-1].end if segments else 0.0
        rtf = elapsed / audio_duration if audio_duration > 0 else 0.0

        # Print results
        print(f"\n{'='*60}")
        print("BENCHMARK RESULTS")
        print(f"{'='*60}")
        print(f"Audio duration:     {audio_duration:.2f}s")
        print(f"Processing time:    {elapsed:.2f}s")
        print(f"Real-Time Factor:   {rtf:.3f}")
        print(f"Segments:           {len(segments)}")
        print(f"{'='*60}\n")

        model_info = pipeline.get_model_info()
        print("Model Configuration:")
        print(json.dumps(model_info, indent=2))

        return 0

    except Exception as e:
        logger.error(f"Benchmark failed: {e}", exc_info=args.verbose)
        return 1


def cmd_info(args: argparse.Namespace) -> int:
    """Display model information command.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code
    """
    logger = logging.getLogger(__name__)

    try:
        Config.initialize(force_cpu=args.cpu)
        pipeline = InferencePipeline()

        info = pipeline.get_model_info()

        print("\n" + "="*60)
        print("SESSION SCRIBE - MODEL INFORMATION")
        print("="*60 + "\n")
        print(json.dumps(info, indent=2))
        print()

        return 0

    except Exception as e:
        logger.error(f"Failed to get model info: {e}", exc_info=args.verbose)
        return 1


def main() -> int:
    """Main CLI entry point.

    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        description="Session Scribe - D&D Transcription and Diarization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # Global arguments
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    parser.add_argument(
        "--cpu",
        action="store_true",
        help="Force CPU usage (disable GPU)"
    )

    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Transcribe command
    transcribe_parser = subparsers.add_parser(
        "transcribe",
        help="Transcribe audio file with speaker diarization"
    )
    transcribe_parser.add_argument(
        "audio_file",
        type=str,
        help="Path to audio file"
    )
    transcribe_parser.add_argument(
        "-o", "--output",
        type=str,
        help="Output JSON file (default: stdout)"
    )
    transcribe_parser.add_argument(
        "-p", "--prompt",
        type=str,
        help="Initial prompt for vocabulary priming (e.g., 'D&D session with Tiefling')"
    )
    transcribe_parser.add_argument(
        "--prompt-file",
        type=str,
        help="File containing initial prompt"
    )
    transcribe_parser.add_argument(
        "--no-vad",
        action="store_true",
        help="Disable VAD filtering"
    )
    transcribe_parser.add_argument(
        "--no-diarization",
        action="store_true",
        help="Disable speaker diarization"
    )
    transcribe_parser.add_argument(
        "--no-merge",
        action="store_true",
        help="Disable merging of adjacent segments"
    )
    transcribe_parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="text",
        help="Output format (default: text)"
    )

    # Benchmark command
    benchmark_parser = subparsers.add_parser(
        "benchmark",
        help="Benchmark model performance on audio file"
    )
    benchmark_parser.add_argument(
        "audio_file",
        type=str,
        help="Path to audio file"
    )

    # Info command
    info_parser = subparsers.add_parser(
        "info",
        help="Display model information"
    )

    # Parse arguments
    args = parser.parse_args()

    # Setup logging
    setup_logging(args.verbose)

    # Execute command
    if args.command == "transcribe":
        return cmd_transcribe(args)
    elif args.command == "benchmark":
        return cmd_benchmark(args)
    elif args.command == "info":
        return cmd_info(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())

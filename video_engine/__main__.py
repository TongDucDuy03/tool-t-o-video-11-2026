import argparse
from pathlib import Path
from .render import run_project


def main():
    parser = argparse.ArgumentParser(
        prog="python -m video_engine",
        description="Universal 2D Explainer Video Engine (YAML -> TTS + Subtitles -> 1080p MP4)",
    )
    parser.add_argument("project_dir", type=str, help="Path to project directory containing kich_ban.yaml")
    parser.add_argument(
        "--format", "-f",
        choices=["1:1", "16:9", "9:16", "all"],
        default="1:1",
        help="Output aspect ratio format (default: 1:1)",
    )
    parser.add_argument("--preview", action="store_true", help="Fast low-res preview mode (540p, 15fps)")
    parser.add_argument("--scene", type=int, default=None, help="Render only a single scene ID (great with --preview)")
    parser.add_argument("--workers", type=int, default=None, help="Parallel worker processes (default: CPU count // 2)")
    args = parser.parse_args()

    run_project(
        project_dir=Path(args.project_dir).resolve(),
        fmt=args.format,
        preview=args.preview,
        only_scene=args.scene,
        workers=args.workers,
    )


if __name__ == "__main__":
    main()

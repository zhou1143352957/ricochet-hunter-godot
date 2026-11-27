"""Generate versioned night-market art with explicit prompt and image inputs."""

import argparse
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import tomllib

from PIL import Image


ROOT = Path(__file__).resolve().parent
HELPER = Path(
    "/Volumes/zhoujie/zhouJieWork/game/emberwell/art/"
    "environment-moba/generate_images.py"
)
CONFIG = Path("/Users/zhoujie/.codex/config.toml")
IMAGE_GEN = Path(
    "/Users/zhoujie/.codex/skills/.system/imagegen/scripts/image_gen.py"
)
REFERENCE_MODEL = "gpt-image-2.5-flare"
TEXT_SIZE = "3840x2160"
ASSET_NAMES = ("plaza", "cast", "skills")


def load_server():
    return tomllib.loads(CONFIG.read_text(encoding="utf-8"))["mcp_servers"][
        "image_studio"
    ]


def server_environment(server):
    return {**os.environ, **server.get("env", {})}


def reference_environment(server):
    environment = server_environment(server)
    environment["OPENAI_API_KEY"] = environment["IMAGE_STUDIO_API_KEY"]
    base_url = environment["IMAGE_STUDIO_BASE_URL"].rstrip("/")
    environment["OPENAI_BASE_URL"] = f"{base_url}/v1"
    return environment


def edit_command(prompt_file, output_path, references, size):
    command = [
        sys.executable,
        str(IMAGE_GEN),
        "edit",
        "--model",
        REFERENCE_MODEL,
        "--prompt-file",
        str(prompt_file),
        "--out",
        str(output_path),
        "--size",
        size,
        "--quality",
        "high",
        "--n",
        "1",
        "--output-format",
        "png",
        "--no-augment",
    ]
    for reference in references:
        command.extend(["--image", str(reference)])
    return command


def generate_with_references(prompt_file, output_path, references, size, server):
    environment = reference_environment(server)
    completed = subprocess.run(
        edit_command(prompt_file, output_path, references, size),
        env=environment,
        capture_output=True,
        text=True,
    )
    for output, stream in (
        (completed.stdout, sys.stdout),
        (completed.stderr, sys.stderr),
    ):
        if output:
            print(
                output.replace(environment["OPENAI_API_KEY"], "[REDACTED]"),
                end="",
                file=stream,
                flush=True,
            )
    completed.check_returncode()
    return [output_path]


def generate_with_mcp(prompt_file, output_path, size, server):
    request = runpy.run_path(str(HELPER), run_name="image_studio_protocol")[
        "request"
    ]
    arguments = {
        "prompt": prompt_file.read_text(encoding="utf-8"),
        "size": size,
        "n": 1,
        "output_dir": str(output_path.parent),
        "filename": output_path.name,
    }
    process = subprocess.Popen(
        [server["command"], *server.get("args", [])],
        env=server_environment(server),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    try:
        request(
            process,
            1,
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "nightmarket-assets", "version": "2.0"},
            },
        )
        response = request(
            process,
            2,
            "tools/call",
            {"name": "image_studio_generate", "arguments": arguments},
        )
        if response.get("isError"):
            raise RuntimeError(
                "\n".join(
                    item["text"]
                    for item in response["content"]
                    if item["type"] == "text"
                )
            )
        payload = json.loads(
            next(
                item["text"]
                for item in response["content"]
                if item["type"] == "text"
            )
        )
        return [Path(item["path"]) for item in payload["images"]]
    finally:
        process.stdin.close()
        process.terminate()
        process.wait(timeout=10)


def make_record(name, prompt_file, references, size, paths, requested_model):
    images = []
    for path in paths:
        with Image.open(path) as picture:
            images.append(
                {
                    "path": str(path.resolve()),
                    "size": list(picture.size),
                    "mode": picture.mode,
                }
            )
    observation = (
        "The bundled CLI does not expose the raw API response."
        if references
        else (
            "The configured MCP does not expose the raw API response; "
            "its model field reflects configuration."
        )
    )
    return {
        "asset": name,
        "art_source": "api",
        "route": (
            "imagegen_bundled_cli_edit"
            if references
            else "configured_image_studio_mcp"
        ),
        "requested_model": requested_model,
        "response_model": None,
        "response_model_observation": observation,
        "prompt": str(prompt_file.resolve()),
        "references": [str(reference.resolve()) for reference in references],
        "requested_size": size,
        "images": images,
    }


def append_record(record):
    destination = ROOT / "generation.json"
    previous = (
        json.loads(destination.read_text(encoding="utf-8"))
        if destination.exists()
        else []
    )
    # Replace the complete manifest only after the new JSON has been written.
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=ROOT, suffix=".json", delete=False
    ) as handle:
        json.dump(previous + [record], handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temporary_path = Path(handle.name)
    temporary_path.replace(destination)


def generate(name, prompt_file, filename, references, size):
    output_path = ROOT / "raw" / filename
    if output_path.exists():
        raise FileExistsError(f"Output exists; choose a new version: {output_path}")
    server = load_server()
    print(
        json.dumps(
            {"generating": name, "requested_size": size, "references": len(references)}
        ),
        flush=True,
    )
    if references:
        paths = generate_with_references(
            prompt_file, output_path, references, size, server
        )
        requested_model = REFERENCE_MODEL
    else:
        paths = generate_with_mcp(prompt_file, output_path, size, server)
        requested_model = server_environment(server)["IMAGE_STUDIO_MODEL"]
    record = make_record(name, prompt_file, references, size, paths, requested_model)
    append_record(record)
    print(json.dumps(record, ensure_ascii=False), flush=True)
    return record


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", metavar="ASSET")
    parser.add_argument("--prompt-file", type=Path)
    parser.add_argument("--filename", help="Versioned PNG filename, e.g. gate-v2.png")
    parser.add_argument("--reference", type=Path, action="append", default=[])
    parser.add_argument("--size")
    args = parser.parse_args(argv)
    unknown_names = [name for name in args.names if name not in ASSET_NAMES]
    if unknown_names:
        parser.error(f"Unknown named assets: {', '.join(unknown_names)}.")
    if args.prompt_file:
        if args.names:
            parser.error("Use --prompt-file or named assets, not both.")
        if not args.filename:
            parser.error("--prompt-file requires --filename.")
        filename_pattern = r"[A-Za-z0-9][A-Za-z0-9._-]*-v[1-9][0-9]*\.png"
        if not re.fullmatch(filename_pattern, args.filename):
            parser.error(
                "--filename must be a versioned PNG name such as gate-v2.png."
            )
    else:
        if not args.names:
            parser.error("Provide --prompt-file with --filename, or named assets.")
        if args.filename or args.reference:
            parser.error("--filename and --reference require --prompt-file.")
    if args.reference and not args.size:
        parser.error("Image-reference generation requires an explicit --size.")
    return args


def main(argv=None):
    args = parse_args(argv)
    (ROOT / "raw").mkdir(exist_ok=True)
    references = [reference.resolve() for reference in args.reference]
    size = args.size or TEXT_SIZE
    if args.prompt_file:
        generate(
            Path(args.filename).stem,
            args.prompt_file.resolve(),
            args.filename,
            references,
            size,
        )
        return
    for name in args.names:
        generate(name, ROOT / "prompts" / f"{name}.txt", f"{name}-v1.png", [], size)


if __name__ == "__main__":
    main()

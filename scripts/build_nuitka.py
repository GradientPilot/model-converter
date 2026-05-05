#!/usr/bin/env python
# coding=utf-8
"""Nuitka build script for Model Converter GUI.

Usage:
    python scripts/build_nuitka.py              # Build with defaults
    python scripts/build_nuitka.py --dry-run    # Show command without running
    python scripts/build_nuitka.py --debug      # Debug build with console
    python scripts/build_nuitka.py --pgo        # Profile-guided optimization
    python scripts/build_nuitka.py --standalone # Standalone instead of onefile
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import yaml


def load_config(config_path: Path) -> dict:
    """Load Nuitka configuration from YAML file.

    Args:
        config_path: Path to the nuitka.yaml config file.

    Returns:
        Parsed configuration dictionary.

    Raises:
        FileNotFoundError: If config file doesn't exist.
        yaml.YAMLError: If config file is invalid YAML.
    """
    with open(config_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_nuitka_command(
    config: dict,
    debug: bool = False,
    pgo: bool = False,
    standalone_only: bool = False,
    output_dir: Path | None = None,
) -> list[str]:
    """Construct Nuitka command from configuration.

    Args:
        config: Parsed configuration dictionary from nuitka.yaml.
        debug: Enable debug mode (console window, verbose output).
        pgo: Enable profile-guided optimization.
        standalone_only: Use standalone mode instead of onefile.
        output_dir: Custom output directory (overrides config).

    Returns:
        List of command-line arguments for Nuitka.
    """
    nuitka_cfg = config["nuitka"]
    cmd = [sys.executable, "-m", "nuitka"]

    # Compiler settings
    compiler = nuitka_cfg["compiler"]
    cmd.extend(["--msvc", compiler["msvc"]])
    if compiler["lto"] == "yes":
        cmd.append("--lto=yes")
    if pgo or compiler.get("pgo"):
        cmd.append("--pgo")

    # Output settings
    output = nuitka_cfg["output"]
    if standalone_only:
        cmd.append("--standalone")
    elif output["onefile"]:
        cmd.append("--onefile")
    cmd.extend(["--output-dir", str(output_dir or output["output_dir"])])
    cmd.extend(["--output-filename", output["output_filename"]])

    # Qt settings
    qt = nuitka_cfg["qt"]
    for plugin in qt["enable_plugin"]:
        cmd.extend(["--enable-plugin", plugin])
    for qt_plugin in qt["include_qt_plugins"]:
        cmd.extend(["--include-qt-plugins", qt_plugin])

    # Include settings
    include = nuitka_cfg["include"]
    cmd.extend(["--main", include["entry_point"]])
    for pkg in include["packages"]:
        cmd.extend(["--include-package", pkg])
    for data_pattern in include["data_files"]:
        cmd.extend(["--include-data-files", data_pattern])

    # Optimization settings
    opt = nuitka_cfg["optimization"]
    if opt["assume_yes_for_downloads"]:
        cmd.append("--assume-yes-for-downloads")
    if opt["remove_output"]:
        cmd.append("--remove-output")
    if opt["show_progress"]:
        cmd.append("--show-progress")
    if opt["verbose"] or debug:
        cmd.append("--verbose")

    # Windows settings
    if sys.platform == "win32":
        win = nuitka_cfg["windows"]
        if not debug and win["disable_console"]:
            cmd.append("--disable-console")
        icon_path = Path(win.get("icon", ""))
        if icon_path.exists():
            cmd.extend(["--windows-icon-from-ico", str(icon_path)])
        if "company_name" in win:
            cmd.extend(["--windows-company-name", win["company_name"]])
        if "product_name" in win:
            cmd.extend(["--windows-product-name", win["product_name"]])
        if "file_version" in win:
            cmd.extend(["--windows-file-version", win["file_version"]])
        if "product_version" in win:
            cmd.extend(["--windows-product-version", win["product_version"]])

    # Debug mode
    if debug:
        cmd.append("--debug")

    return cmd


def main() -> int:
    """Main entry point for the build script.

    Returns:
        Exit code (0 for success, non-zero for failure).
    """
    parser = argparse.ArgumentParser(
        description="Build Model Converter with Nuitka",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python scripts/build_nuitka.py              # Build with defaults
    python scripts/build_nuitka.py --dry-run    # Show command without running
    python scripts/build_nuitka.py --debug      # Debug build with console
    python scripts/build_nuitka.py --pgo        # Profile-guided optimization
    python scripts/build_nuitka.py --standalone # Standalone instead of onefile
        """,
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print command without executing",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode (keeps console window, verbose output)",
    )
    parser.add_argument(
        "--pgo",
        action="store_true",
        help="Enable profile-guided optimization (slower build, faster executable)",
    )
    parser.add_argument(
        "--standalone",
        action="store_true",
        help="Use standalone mode instead of onefile (creates directory with dependencies)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Custom output directory (overrides config)",
    )
    args = parser.parse_args()

    project_root = Path(__file__).parent.parent
    config_path = project_root / "config" / "nuitka.yaml"

    if not config_path.exists():
        print(f"Error: Config file not found: {config_path}")
        return 1

    try:
        config = load_config(config_path)
    except yaml.YAMLError as e:
        print(f"Error: Invalid YAML in config file: {e}")
        return 1

    cmd = build_nuitka_command(
        config,
        debug=args.debug,
        pgo=args.pgo,
        standalone_only=args.standalone,
        output_dir=args.output_dir,
    )

    print("Nuitka command:")
    print(" ".join(cmd))

    if args.dry_run:
        print("\n[DRY RUN] Command not executed.")
        return 0

    print("\nStarting build...")
    try:
        result = subprocess.run(cmd, cwd=project_root)
    except FileNotFoundError:
        print("Error: Nuitka not found. Install with: pip install nuitka")
        return 1
    except KeyboardInterrupt:
        print("\nBuild cancelled by user.")
        return 130

    if result.returncode == 0:
        output_dir = args.output_dir or config["nuitka"]["output"]["output_dir"]
        print(f"\nBuild successful! Output: {project_root / output_dir}")
    else:
        print(f"\nBuild failed with code: {result.returncode}")

    return result.returncode


if __name__ == "__main__":
    sys.exit(main())

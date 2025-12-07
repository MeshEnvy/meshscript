#!/usr/bin/env python3
"""
Build script for Espruino embedded files.

This script builds Espruino embedded files using the Espruino Makefile.
Generated files are placed in src/generated/
"""

import os
import sys
import subprocess
from pathlib import Path

# Get the project root directory (parent of scripts/)
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
ESPRUINO_DIR = PROJECT_ROOT / "Espruino"
GENERATED_DIR = PROJECT_ROOT / "src" / "generated"


def run_command(cmd, cwd=None, capture_output=False):
    """Run a command and check for errors."""
    try:
        if capture_output:
            result = subprocess.run(
                cmd,
                cwd=cwd,
                check=True,
                capture_output=True,
                text=True,
                shell=isinstance(cmd, str)
            )
            return result.stdout
        else:
            subprocess.run(cmd, cwd=cwd, check=True, shell=isinstance(cmd, str))
            return None
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {' '.join(cmd) if isinstance(cmd, list) else cmd}")
        if capture_output and e.stderr:
            print(f"Error output: {e.stderr}")
        sys.exit(1)


def build_espruino_embedded():
    """Build Espruino embedded files using make."""
    print("=" * 60)
    print("Building Espruino embedded files...")
    print("=" * 60)
    
    if not ESPRUINO_DIR.exists():
        print(f"Error: Espruino directory not found at {ESPRUINO_DIR}")
        sys.exit(1)
    
    # Run make BOARD=EMBED
    print(f"Running make in {ESPRUINO_DIR}")
    run_command(["make", "BOARD=EMBED"], cwd=ESPRUINO_DIR)
    
    # Copy generated files to generated directory
    espruino_bin_dir = ESPRUINO_DIR / "bin"
    files_to_copy = ["espruino_embedded.c", "espruino_embedded.h", "jstypes.h"]
    
    # Ensure generated directory exists
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    
    print("\nCopying generated files to src/generated/...")
    for filename in files_to_copy:
        src = espruino_bin_dir / filename
        dst = GENERATED_DIR / filename
        
        if not src.exists():
            print(f"Error: Generated file not found: {src}")
            sys.exit(1)
        
        # Read and write to copy (works cross-platform)
        dst.write_bytes(src.read_bytes())
        print(f"  Copied: {filename}")
    
    print("Espruino embedded files built successfully!")


def main():
    """Main build process."""
    print("\n" + "=" * 60)
    print("Espruino Build Script")
    print("=" * 60)
    
    # Ensure generated directory exists
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    
    # Build Espruino embedded files
    build_espruino_embedded()
    
    print("\n" + "=" * 60)
    print("Build completed successfully!")
    print("=" * 60)
    print("\nGenerated files in src/generated/:")
    print("  - espruino_embedded.c")
    print("  - espruino_embedded.h")
    print("  - jstypes.h")
    print()


if __name__ == "__main__":
    main()

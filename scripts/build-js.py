#!/usr/bin/env python3
"""
Build script for JavaScript API headers.

This script converts TypeScript API definitions to JavaScript and wraps them in C++ headers.
Generated files are placed in src/generated/
"""

import os
import sys
import subprocess
from pathlib import Path

# Get the project root directory (parent of scripts/)
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
SRC_DIR = PROJECT_ROOT / "src"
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


def generate_cpp_header(js_code, is_minified):
    """Generate a C++ header file with embedded JavaScript code."""
    variant = "min" if is_minified else "debug"
    guard = f"JS_API_{variant.upper()}_H"
    
    header = f"""/*
 * Auto-generated file - DO NOT EDIT
 * Generated from api.ts using build-js.py
 * 
 * This file contains the JavaScript bootstrap code that initializes
 * the Meshtastic API for Espruino scripts.
 */

#ifndef {guard}
#define {guard}

// Bootstrap JavaScript code executed when Espruino initializes
const char* JS_API_BOOTSTRAP = R"js({js_code})js";

#endif // {guard}
"""
    return header


def build_api_headers():
    """Build JavaScript API headers from TypeScript using esbuild."""
    print("=" * 60)
    print("Building API bootstrap headers...")
    print("=" * 60)
    
    api_ts = SRC_DIR / "api.ts"
    if not api_ts.exists():
        print(f"Error: api.ts not found at {api_ts}")
        sys.exit(1)
    
    # Ensure generated directory exists
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    
    # Build debug version
    print("\nBuilding debug version...")
    debug_js = run_command(
        ["npx", "esbuild", "api.ts", "--bundle", "--format=iife", "--target=es2015", "--loader:.ts=ts"],
        cwd=SRC_DIR,
        capture_output=True
    )
    
    # Write intermediate JavaScript file to generated
    debug_js_path = GENERATED_DIR / "api.debug.js"
    debug_js_path.write_text(debug_js)
    print(f"  Wrote intermediate: src/generated/api.debug.js")
    
    debug_header = generate_cpp_header(debug_js, is_minified=False)
    debug_path = GENERATED_DIR / "js_api.debug.h"
    debug_path.write_text(debug_header)
    print(f"  Generated: src/generated/js_api.debug.h")
    
    # Build minified version
    print("\nBuilding minified version...")
    min_js = run_command(
        ["npx", "esbuild", "api.ts", "--bundle", "--format=iife", "--target=es2015", "--minify", "--loader:.ts=ts"],
        cwd=SRC_DIR,
        capture_output=True
    )
    
    # Write intermediate JavaScript file to generated
    min_js_path = GENERATED_DIR / "api.min.js"
    min_js_path.write_text(min_js)
    print(f"  Wrote intermediate: src/generated/api.min.js")
    
    min_header = generate_cpp_header(min_js, is_minified=True)
    min_path = GENERATED_DIR / "js_api.min.h"
    min_path.write_text(min_header)
    print(f"  Generated: src/generated/js_api.min.h")
    
    print("\nAPI bootstrap headers built successfully!")


def main():
    """Main build process."""
    print("\n" + "=" * 60)
    print("JavaScript API Build Script")
    print("=" * 60)
    
    # Ensure generated directory exists
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    
    # Build API bootstrap headers
    build_api_headers()
    
    print("\n" + "=" * 60)
    print("Build completed successfully!")
    print("=" * 60)
    print("\nGenerated files in src/generated/:")
    print("  - api.debug.js")
    print("  - api.min.js")
    print("  - js_api.debug.h")
    print("  - js_api.min.h")
    print()


if __name__ == "__main__":
    main()

"""
EP-133 Keycap Generator
=======================
Pure Python STL generation - NO BLENDER REQUIRED!

Uses trimesh for mesh operations and freetype-py for font rendering.
"""

import os
import numpy as np
import trimesh
from font_to_mesh import text_to_mesh, load_stl, save_stl


# ============ CONFIGURATION ============
PROJECT_DIR = "/Users/gordoncyrus/Documents/RIDDIM N' TING/EP SERIES 3D PRINTS/teenage-engineering-ep-133-ko-ii-ep-1320-medieval-ep-40-riddim-keycap-model_files"
BASE_STL_PATH = os.path.join(PROJECT_DIR, "ep133_keycap.stl")
FONT_PATH = os.path.join(PROJECT_DIR, "digitalix.ttf")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "keycap-generator", "output")

ENGRAVE_DEPTH = 0.8   # mm into the keycap
TEXT_SIZE = 10.0      # mm
GRID_SPACING = 20.0   # mm between keycaps

# 20 Keycaps: (filename, character)
KEYCAPS = [
    ("0", "0"),
    ("1", "1"),
    ("2", "2"),
    ("3", "3"),
    ("4", "4"),
    ("5", "5"),
    ("6", "6"),
    ("7", "7"),
    ("8", "8"),
    ("9", "9"),
    ("plus", "+"),
    ("minus", "-"),
    ("D", "D"),
    ("B", "B"),
    ("K", "K"),
    ("X", "X"),
    ("E", "E"),
    ("C", "C"),
    ("S", "S"),
    ("R", "R"),
]


def get_keycap_bounds(mesh: trimesh.Trimesh) -> dict:
    """Get bounding box info for a mesh."""
    bounds = mesh.bounds
    return {
        'min_x': bounds[0][0],
        'max_x': bounds[1][0],
        'min_y': bounds[0][1],
        'max_y': bounds[1][1],
        'min_z': bounds[0][2],
        'max_z': bounds[1][2],
        'center_x': (bounds[0][0] + bounds[1][0]) / 2,
        'center_y': (bounds[0][1] + bounds[1][1]) / 2,
        'center_z': (bounds[0][2] + bounds[1][2]) / 2,
    }


def create_engraved_keycap(base_mesh: trimesh.Trimesh, char: str,
                           font_path: str, engrave_depth: float = 0.8,
                           text_size: float = 10.0) -> trimesh.Trimesh:
    """
    Create a keycap with engraved text on the bottom surface.

    Args:
        base_mesh: The base keycap mesh
        char: Character to engrave
        font_path: Path to TTF font
        engrave_depth: How deep to engrave (mm)
        text_size: Size of text (mm)

    Returns:
        New mesh with engraving
    """
    # Get keycap bounds
    bounds = get_keycap_bounds(base_mesh)

    # Create text mesh (cutter)
    cutter = text_to_mesh(
        font_path=font_path,
        text=char,
        size=text_size,
        height=engrave_depth + 0.5,  # Extra height for clean cut
        mirror_x=True  # Mirror for bottom view
    )

    if cutter is None:
        print(f"  Failed to create text mesh for '{char}'")
        return base_mesh.copy()

    # Position cutter at bottom center of keycap
    cutter.apply_translation([
        bounds['center_x'],
        bounds['center_y'],
        bounds['min_z'] - 0.1  # Slightly below bottom surface
    ])

    # Perform boolean difference
    try:
        result = base_mesh.difference(cutter, engine='blender')
    except:
        try:
            result = base_mesh.difference(cutter, engine='manifold')
        except:
            try:
                # Fallback to scad if available
                result = base_mesh.difference(cutter)
            except Exception as e:
                print(f"  Boolean failed for '{char}': {e}")
                return base_mesh.copy()

    return result


def generate_all_keycaps(base_stl_path: str, font_path: str, output_dir: str,
                         keycaps: list, engrave_depth: float = 0.8,
                         text_size: float = 10.0):
    """
    Generate all keycaps with engravings.

    Args:
        base_stl_path: Path to base keycap STL
        font_path: Path to TTF font
        output_dir: Directory to save output STLs
        keycaps: List of (filename, character) tuples
        engrave_depth: Engraving depth in mm
        text_size: Text size in mm
    """
    os.makedirs(output_dir, exist_ok=True)

    print("=" * 50)
    print("EP-133 Keycap Generator (Pure Python)")
    print("=" * 50)

    # Load base keycap
    print(f"\nLoading base keycap: {base_stl_path}")
    base_mesh = load_stl(base_stl_path)
    bounds = get_keycap_bounds(base_mesh)
    print(f"  Dimensions: {bounds['max_x'] - bounds['min_x']:.2f} x "
          f"{bounds['max_y'] - bounds['min_y']:.2f} x "
          f"{bounds['max_z'] - bounds['min_z']:.2f} mm")

    print(f"\nFont: {font_path}")
    print(f"Output: {output_dir}")
    print(f"\nGenerating {len(keycaps)} keycaps...")

    for i, (name, char) in enumerate(keycaps):
        print(f"  [{i+1}/{len(keycaps)}] Creating keycap_{name} ('{char}')...")

        try:
            result = create_engraved_keycap(
                base_mesh=base_mesh,
                char=char,
                font_path=font_path,
                engrave_depth=engrave_depth,
                text_size=text_size
            )

            output_path = os.path.join(output_dir, f"keycap_{name}.stl")
            save_stl(result, output_path)
            print(f"    Saved: {output_path}")

        except Exception as e:
            print(f"    ERROR: {e}")

    print("\n" + "=" * 50)
    print("DONE!")
    print("=" * 50)


if __name__ == "__main__":
    generate_all_keycaps(
        base_stl_path=BASE_STL_PATH,
        font_path=FONT_PATH,
        output_dir=OUTPUT_DIR,
        keycaps=KEYCAPS,
        engrave_depth=ENGRAVE_DEPTH,
        text_size=TEXT_SIZE
    )

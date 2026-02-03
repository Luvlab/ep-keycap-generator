"""
Font to 3D Mesh Converter
=========================
Converts TTF font glyphs to 3D meshes using freetype-py and trimesh.
No Blender required!
"""

import numpy as np
import freetype
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
import trimesh


def get_glyph_outline(font_path: str, char: str, size: float = 12.0) -> list:
    """
    Extract glyph outline as a list of contours from a TTF font.
    Each contour is a list of (x, y) points.
    """
    face = freetype.Face(font_path)
    # Set size in 1/64th of points, at 72 DPI
    face.set_char_size(int(size * 64 * 64))

    face.load_char(char, freetype.FT_LOAD_NO_BITMAP)
    outline = face.glyph.outline

    contours = []
    start = 0

    for end in outline.contours:
        points = []
        tags = outline.tags[start:end + 1]
        coords = outline.points[start:end + 1]

        # Convert outline to points (simplified - ignores curves for now)
        i = 0
        while i < len(coords):
            x, y = coords[i]
            # Scale down from font units
            points.append((x / 64.0, y / 64.0))
            i += 1

        if len(points) >= 3:
            contours.append(points)
        start = end + 1

    return contours


def contours_to_polygon(contours: list) -> Polygon:
    """
    Convert font contours to a Shapely polygon.
    Handles holes (inner contours like in 'O', 'D', 'B', etc.)
    """
    if not contours:
        return None

    # Sort contours by area (largest first = exterior)
    polygons = []
    for contour in contours:
        if len(contour) >= 3:
            try:
                poly = Polygon(contour)
                if poly.is_valid and poly.area > 0:
                    polygons.append(poly)
            except:
                pass

    if not polygons:
        return None

    # Sort by area descending
    polygons.sort(key=lambda p: p.area, reverse=True)

    # The largest polygon is the exterior
    exterior = polygons[0]

    # Remaining polygons that are inside the exterior are holes
    holes = []
    for poly in polygons[1:]:
        if exterior.contains(poly):
            holes.append(poly)

    # Create polygon with holes
    if holes:
        # Subtract holes from exterior
        result = exterior
        for hole in holes:
            result = result.difference(hole)
        return result

    return exterior


def polygon_to_3d_mesh(polygon: Polygon, height: float = 1.0, z_offset: float = 0.0) -> trimesh.Trimesh:
    """
    Extrude a 2D Shapely polygon into a 3D mesh.
    """
    if polygon is None or polygon.is_empty:
        return None

    # Use trimesh's extrude_polygon function
    try:
        mesh = trimesh.creation.extrude_polygon(polygon, height)
        # Move to z_offset
        mesh.apply_translation([0, 0, z_offset])
        return mesh
    except Exception as e:
        print(f"Extrusion failed: {e}")
        return None


def text_to_mesh(font_path: str, text: str, size: float = 12.0,
                 height: float = 1.0, mirror_x: bool = True) -> trimesh.Trimesh:
    """
    Convert a text string to a 3D mesh.

    Args:
        font_path: Path to TTF font file
        text: Text to convert (single character recommended)
        size: Font size in mm
        height: Extrusion height in mm
        mirror_x: Mirror horizontally (for bottom engravings)

    Returns:
        trimesh.Trimesh object
    """
    contours = get_glyph_outline(font_path, text, size)

    if not contours:
        print(f"No contours found for '{text}'")
        return None

    # Mirror X if needed
    if mirror_x:
        contours = [[(-x, y) for x, y in contour] for contour in contours]

    polygon = contours_to_polygon(contours)

    if polygon is None:
        print(f"Could not create polygon for '{text}'")
        return None

    # Center the polygon
    centroid = polygon.centroid
    polygon = Polygon([(x - centroid.x, y - centroid.y) for x, y in polygon.exterior.coords])

    mesh = polygon_to_3d_mesh(polygon, height)

    return mesh


def load_stl(filepath: str) -> trimesh.Trimesh:
    """Load an STL file."""
    return trimesh.load(filepath)


def boolean_difference(base: trimesh.Trimesh, cutter: trimesh.Trimesh) -> trimesh.Trimesh:
    """
    Perform boolean difference: base - cutter
    """
    try:
        result = base.difference(cutter)
        return result
    except Exception as e:
        print(f"Boolean difference failed: {e}")
        return base


def save_stl(mesh: trimesh.Trimesh, filepath: str):
    """Save mesh to STL file."""
    mesh.export(filepath)


# Test
if __name__ == "__main__":
    import os

    PROJECT_DIR = "/Users/gordoncyrus/Documents/RIDDIM N' TING/EP SERIES 3D PRINTS/teenage-engineering-ep-133-ko-ii-ep-1320-medieval-ep-40-riddim-keycap-model_files"
    FONT_PATH = os.path.join(PROJECT_DIR, "digitalix.ttf")

    # Test with character "5"
    mesh = text_to_mesh(FONT_PATH, "5", size=12.0, height=1.0)

    if mesh:
        print(f"Created mesh with {len(mesh.vertices)} vertices, {len(mesh.faces)} faces")
        save_stl(mesh, os.path.join(PROJECT_DIR, "keycap-generator", "test_5.stl"))
        print("Saved test_5.stl")
    else:
        print("Failed to create mesh")

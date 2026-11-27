"""Author the production plaza paving, camera, and lighting in Blender."""

import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
import random
import shutil
import sys

import bmesh
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

SOURCE = Path(__file__).resolve().parent
ASSET_VERSION = "v9"
CANVAS = (1600, 900)
ELEVATION = math.radians(55.0)
ACTOR_HEIGHT_METRES = 1.7
ACTOR_HEIGHT_PIXELS = 82.0
PIXELS_PER_METRE = ACTOR_HEIGHT_PIXELS / (ACTOR_HEIGHT_METRES * math.cos(ELEVATION))
GROUND_PIXELS_PER_METRE = PIXELS_PER_METRE * math.sin(ELEVATION)
GROUND_WIDTH = 21.6
GROUND_DEPTH = 14.4
STONE_THICKNESS = 0.12
FOUNDATION_DEPTH = 0.16
FOUNDATION_TOP = -0.026
JOINT_WIDTH_RANGE = (0.012, 0.020)
BEVEL_WIDTH_RANGE = (0.008, 0.012)
MIN_STONE_EDGE = 0.03
SURFACE_METRES_PER_REPEAT = 0.88
MOSS_METRES_PER_REPEAT = 0.36
MOSS_ROOT_HEIGHT = -0.028
MOSS_STONE_CLEARANCE = 0.0006
STONE_TINTS = (
    (0.94, 0.96, 0.97),
    (0.88, 0.95, 1.00),
    (1.00, 0.985, 0.94),
    (0.72, 0.76, 0.83),
    (0.99, 0.90, 0.78),
    (0.85, 0.87, 0.87),
)
ANCHORS = {
    "FieldTopLeft": (210.0, 200.0),
    "FieldTopRight": (1550.0, 200.0),
    "FieldBottomLeft": (210.0, 660.0),
    "FieldBottomRight": (1550.0, 660.0),
    "Camp": (185.0, 385.0),
    "FieldCentre": (880.0, 430.0),
}


@dataclass(frozen=True)
class PavingCell:
    centre: tuple[float, float]
    outline: tuple[tuple[float, float], ...]
    joint_width: float
    bevel_width: float
    fractured: bool
    seam_outline: tuple[tuple[float, float], ...]
    corner_rounding: tuple[float, ...]
    edge_erosion: tuple[float, ...]
    edge_subdivision: tuple[bool, ...]
    surface_tilt: tuple[float, float]
    wear_phase: float
    weather_cracked: bool


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stone-image", type=Path, required=True)
    parser.add_argument("--moss-image", type=Path, required=True)
    return parser.parse_args(argv)


def material(name, color, roughness):
    result = bpy.data.materials.new(name)
    principled = result.node_tree.nodes.get("Principled BSDF")
    principled.inputs["Base Color"].default_value = (*color, 1.0)
    principled.inputs["Roughness"].default_value = roughness
    return result, principled


def blur_surface(values, radius):
    offsets = np.arange(-radius, radius + 1)
    weights = np.exp(-0.5 * (offsets / max(radius * 0.45, 1.0)) ** 2)
    weights /= weights.sum()
    horizontal = sum(
        weight * np.roll(values, int(offset), axis=1)
        for offset, weight in zip(offsets, weights, strict=True)
    )
    return sum(
        weight * np.roll(horizontal, int(offset), axis=0)
        for offset, weight in zip(offsets, weights, strict=True)
    )


def save_surface_map(textures, name, rgb):
    height, width = rgb.shape[:2]
    image = bpy.data.images.new(name, width=width, height=height, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    rgba = np.concatenate((rgb, np.ones((height, width, 1))), axis=2)
    image.pixels.foreach_set(rgba.astype(np.float32).ravel())
    image.filepath_raw = str(textures / (name + ".png"))
    image.file_format = "PNG"
    image.save()
    image.pack()
    return image


def surface_relief_maps(base_color, textures, prefix, repeat_metres, moss=False):
    width, height = base_color.size
    pixels = np.empty(width * height * 4, dtype=np.float32)
    base_color.pixels.foreach_get(pixels)
    rgb = pixels.reshape(height, width, 4)[:, :, :3]
    luminance = rgb @ np.array((0.2126, 0.7152, 0.0722))
    fine = blur_surface(luminance, 2)
    broad = blur_surface(luminance, 18)
    if moss:
        relief = (fine - broad) * 0.020 + (luminance - fine) * 0.004
        roughness = np.clip(0.92 - (fine - broad) * 0.24, 0.85, 0.97)
    else:
        # Dark, narrow painted fissures become recesses in the same surface map.
        fissures = np.maximum(broad - luminance - 0.018, 0.0)
        relief = (fine - broad) * 0.011 + (luminance - fine) * 0.002
        relief -= fissures * 0.011
        roughness = np.clip(0.86 + (broad - fine) * 0.32, 0.78, 0.95)
    dx = np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)
    dy = np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)
    normal = np.stack(
        (
            -dx * width / (2.0 * repeat_metres),
            -dy * height / (2.0 * repeat_metres),
            np.ones_like(relief),
        ),
        axis=2,
    )
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    normal = save_surface_map(
        textures, f"{prefix}-normal-{ASSET_VERSION}", normal * 0.5 + 0.5
    )
    roughness = save_surface_map(
        textures,
        f"{prefix}-roughness-{ASSET_VERSION}",
        np.repeat(roughness[:, :, None], 3, axis=2),
    )
    return normal, roughness


def connect_relief(result, principled, normal, roughness):
    nodes, links = result.node_tree.nodes, result.node_tree.links
    normal_texture = nodes.new("ShaderNodeTexImage")
    normal_texture.image = normal
    normal_texture.extension = "REPEAT"
    normal_map = nodes.new("ShaderNodeNormalMap")
    normal_map.inputs["Strength"].default_value = 1.0
    links.new(normal_texture.outputs["Color"], normal_map.inputs["Color"])
    links.new(normal_map.outputs["Normal"], principled.inputs["Normal"])
    roughness_texture = nodes.new("ShaderNodeTexImage")
    roughness_texture.image = roughness
    roughness_texture.extension = "REPEAT"
    channels = nodes.new("ShaderNodeSeparateColor")
    links.new(roughness_texture.outputs["Color"], channels.inputs["Color"])
    links.new(channels.outputs["Green"], principled.inputs["Roughness"])


def multiply_color(result, color, factor):
    variation = result.node_tree.nodes.new("ShaderNodeMix")
    variation.data_type = "RGBA"
    variation.blend_type = "MULTIPLY"
    inputs = {socket.identifier: socket for socket in variation.inputs}
    inputs["Factor_Float"].default_value = 1.0
    result.node_tree.links.new(color, inputs["A_Color"])
    if isinstance(factor, tuple):
        inputs["B_Color"].default_value = factor
    else:
        result.node_tree.links.new(factor, inputs["B_Color"])
    return next(
        socket for socket in variation.outputs if socket.identifier == "Result_Color"
    )


def stone_material(stone_image, normal, roughness):
    result, principled = material("BlueGrayWeatheredFlagstone", (0.31, 0.36, 0.42), 1.0)
    color = result.node_tree.nodes.new("ShaderNodeTexImage")
    color.image = stone_image
    color.extension = "REPEAT"
    wear = result.node_tree.nodes.new("ShaderNodeVertexColor")
    wear.layer_name = "Weathering"
    painted_color = multiply_color(
        result, color.outputs["Color"], wear.outputs["Color"]
    )
    result.node_tree.links.new(painted_color, principled.inputs["Base Color"])
    connect_relief(result, principled, normal, roughness)
    return result


def moss_material(moss_image, normal, roughness):
    result, principled = material("ForestGreenJointMoss", (0.12, 0.18, 0.07), 1.0)
    color = result.node_tree.nodes.new("ShaderNodeTexImage")
    color.image = moss_image
    color.extension = "REPEAT"
    painted_color = multiply_color(
        result, color.outputs["Color"], (0.72, 1.0, 0.84, 1.0)
    )
    result.node_tree.links.new(painted_color, principled.inputs["Base Color"])
    connect_relief(result, principled, normal, roughness)
    return result


def simplify_outline(outline):
    points = list(outline)
    while True:
        assert len(points) >= 3
        for index, point in enumerate(points):
            previous = points[index - 1]
            following = points[(index + 1) % len(points)]
            edge_a = (point[0] - previous[0], point[1] - previous[1])
            edge_b = (following[0] - point[0], following[1] - point[1])
            turn = abs(edge_a[0] * edge_b[1] - edge_a[1] * edge_b[0])
            if (
                math.hypot(*edge_b) < MIN_STONE_EDGE
                or turn < math.hypot(*edge_a) * math.hypot(*edge_b) * 0.00001
            ):
                del points[index]
                break
        else:
            return points


def inset_outline(outline, distance):
    planes = []
    for index, point in enumerate(outline):
        following = outline[(index + 1) % len(outline)]
        edge = (following[0] - point[0], following[1] - point[1])
        length = math.hypot(*edge)
        normal = (-edge[1] / length, edge[0] / length)
        limit = normal[0] * point[0] + normal[1] * point[1] + distance
        planes.append((normal, limit))
    inset = []
    for index, (normal, limit) in enumerate(planes):
        previous_normal, previous_limit = planes[index - 1]
        determinant = previous_normal[0] * normal[1] - previous_normal[1] * normal[0]
        assert determinant > 1e-8, (index, determinant)
        inset.append(
            (
                (previous_limit * normal[1] - limit * previous_normal[1]) / determinant,
                (previous_normal[0] * limit - normal[0] * previous_limit) / determinant,
            )
        )
    for index, point in enumerate(inset):
        previous = inset[index - 1]
        following = inset[(index + 1) % len(inset)]
        turn = (point[0] - previous[0]) * (following[1] - point[1]) - (
            point[1] - previous[1]
        ) * (following[0] - point[0])
        assert turn > 1e-10, (index, turn)
    return inset


def rounded_stone_outline(cell, inset_distance=0.0):
    outline = (
        inset_outline(cell.outline, inset_distance) if inset_distance else cell.outline
    )
    result = []
    for index, point in enumerate(outline):
        previous, following = outline[index - 1], outline[(index + 1) % len(outline)]
        cut = cell.corner_rounding[index]
        incoming_fraction = cut / math.dist(
            cell.outline[index], cell.outline[index - 1]
        )
        outgoing_fraction = cut / math.dist(
            cell.outline[index], cell.outline[(index + 1) % len(outline)]
        )
        incoming = tuple(
            point[axis] + (previous[axis] - point[axis]) * incoming_fraction
            for axis in range(2)
        )
        outgoing = tuple(
            point[axis] + (following[axis] - point[axis]) * outgoing_fraction
            for axis in range(2)
        )
        for blend in (0.18, 0.82):
            result.append(
                tuple(
                    incoming[axis] * (1.0 - blend) ** 2
                    + point[axis] * 2.0 * blend * (1.0 - blend)
                    + outgoing[axis] * blend**2
                    for axis in range(2)
                )
            )
        if cell.edge_subdivision[index]:
            edge = (following[0] - point[0], following[1] - point[1])
            length = math.hypot(*edge)
            normal = (-edge[1] / length, edge[0] / length)
            result.append(
                tuple(
                    (point[axis] + following[axis]) * 0.5
                    + normal[axis] * cell.edge_erosion[index]
                    for axis in range(2)
                )
            )
    return result


def stone_surface_height(point, cell):
    x, y = point
    return (
        cell.surface_tilt[0] * x
        + cell.surface_tilt[1] * y
        + 0.0011 * math.sin(x * 8.0 + cell.wear_phase) * math.cos(y * 7.0)
        + 0.0015 * math.exp(-(x * x + y * y) / 0.055)
    )


def segment_distance(point, start, end):
    edge = (end[0] - start[0], end[1] - start[1])
    delta = (point[0] - start[0], point[1] - start[1])
    fraction = max(
        0.0,
        min(
            1.0,
            sum(a * b for a, b in zip(delta, edge))
            / sum(value * value for value in edge),
        ),
    )
    return math.dist(
        point, (start[0] + edge[0] * fraction, start[1] + edge[1] * fraction)
    )


def ray_outline_extent(outline, direction):
    limits = []
    for index, point in enumerate(outline):
        following = outline[(index + 1) % len(outline)]
        edge = (following[0] - point[0], following[1] - point[1])
        normal = (-edge[1], edge[0])
        limit = sum(normal[axis] * point[axis] for axis in range(2))
        facing = sum(normal[axis] * direction[axis] for axis in range(2))
        if facing < -1e-8:
            limits.append(limit / facing)
    extent = min(limits)
    assert extent > 0.0
    return extent


def weathered_crack_paths(cell):
    if not cell.weather_cracked:
        return []
    inner = [
        (point[0] * 0.72, point[1] * 0.72)
        for point in inset_outline(cell.outline, cell.bevel_width)
    ]
    angle = cell.wear_phase * 1.37
    direction = (math.cos(angle), math.sin(angle))
    normal = (-direction[1], direction[0])
    forward = ray_outline_extent(inner, direction)
    backward = ray_outline_extent(inner, (-direction[0], -direction[1]))
    fractions = (-backward * 0.68, -backward * 0.17, forward * 0.22, forward * 0.69)
    main = [
        tuple(
            direction[axis] * distance
            + normal[axis] * 0.007 * math.sin(index * 2.2 + cell.wear_phase)
            for axis in range(2)
        )
        for index, distance in enumerate(fractions)
    ]
    branch_extent = ray_outline_extent(inner, normal)
    branch_end = tuple(normal[axis] * branch_extent * 0.60 for axis in range(2))
    branch_mid = tuple((main[2][axis] + branch_end[axis]) * 0.5 for axis in range(2))
    return [main, [main[2], branch_mid, branch_end]]


def crack_recess(point, paths):
    if not paths:
        return 0.0
    distance = min(
        segment_distance(point, start, end)
        for path in paths
        for start, end in zip(path, path[1:])
    )
    return 0.0032 * max(0.0, 1.0 - distance / 0.0038) ** 1.5


def stone_geometry(cell):
    outlines = [
        rounded_stone_outline(cell, distance)
        for distance in (0.0, 0.0, cell.bevel_width * 0.35, cell.bevel_width)
    ]
    count = len(outlines[0])
    assert all(len(outline) == count for outline in outlines)
    paths = weathered_crack_paths(cell)
    vertices = []
    for ring, outline in enumerate(outlines):
        for point in outline:
            top = stone_surface_height(point, cell)
            height = (
                -STONE_THICKNESS,
                top - cell.bevel_width,
                top - cell.bevel_width * 0.30,
                top,
            )[ring]
            vertices.append((*point, height))
    faces = [tuple(reversed(range(count)))]
    faces.extend(
        (
            ring * count + index,
            ring * count + (index + 1) % count,
            (ring + 1) * count + (index + 1) % count,
            (ring + 1) * count + index,
        )
        for ring in range(3)
        for index in range(count)
    )
    cap_points = [Vector(point) for point in outlines[-1]]
    cap_points.append(Vector((0.0, 0.0)))
    constraints = []
    for path in paths:
        tracks = []
        for lateral in (-0.0038, 0.0, 0.0038):
            track = []
            for index, point in enumerate(path):
                previous = path[max(index - 1, 0)]
                following = path[min(index + 1, len(path) - 1)]
                tangent = (following[0] - previous[0], following[1] - previous[1])
                length = math.hypot(*tangent)
                offset = (-tangent[1] / length * lateral, tangent[0] / length * lateral)
                track.append(len(cap_points))
                cap_points.append(Vector((point[0] + offset[0], point[1] + offset[1])))
            constraints.extend(zip(track, track[1:]))
            tracks.append(track)
        for end in (0, -1):
            constraints.extend(
                ((tracks[0][end], tracks[1][end]), (tracks[1][end], tracks[2][end]))
            )
    cap_vertices, _edges, cap_faces, original, *_ids = delaunay_2d_cdt(
        cap_points, constraints, [list(range(count))], 1, 0.0000001, True
    )
    cap_indices = []
    for point, origins in zip(cap_vertices, original, strict=True):
        boundary = [index for index in origins if index < count]
        if boundary:
            cap_indices.append(count * 3 + boundary[0])
        else:
            cap_indices.append(len(vertices))
            vertices.append(
                (
                    point.x,
                    point.y,
                    stone_surface_height(point, cell) - crack_recess(point, paths),
                )
            )
    faces.extend(tuple(cap_indices[index] for index in face) for face in cap_faces)
    mesh = bpy.data.meshes.new("WeatheredStoneConstruction")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for polygon in mesh.polygons:
        polygon.use_smooth = polygon.normal.z > -0.1
    return mesh, paths


def append_piece(mesh, centre, rng, geometry, surface_repeat):
    vertices, faces, uv_faces = geometry
    offset = len(vertices)
    vertices.extend(
        (vertex.co.x + centre[0], vertex.co.y + centre[1], vertex.co.z)
        for vertex in mesh.vertices
    )
    uv_shift = (rng.random(), rng.random())
    uv_mirror = -1.0 if rng.random() < 0.5 else 1.0
    angle = rng.uniform(0.0, math.tau)
    cosine, sine = math.cos(angle), math.sin(angle)
    for polygon in mesh.polygons:
        indices = list(polygon.vertices)
        faces.append(tuple(offset + index for index in indices))
        uv_polygon = []
        for index in indices:
            point = mesh.vertices[index].co
            if abs(polygon.normal.z) > 0.7:
                u, v = point.x, point.y
            elif abs(polygon.normal.x) > abs(polygon.normal.y):
                u, v = point.y, point.z
            else:
                u, v = point.x, point.z
            uv_polygon.append(
                (
                    (u * cosine - v * sine) * uv_mirror / surface_repeat + uv_shift[0],
                    (u * sine + v * cosine) / surface_repeat + uv_shift[1],
                )
            )
        uv_faces.append(uv_polygon)


def clip_polygon(points, normal, limit):
    if not points:
        return []
    clipped = []
    previous = points[-1]
    previous_distance = previous[0] * normal[0] + previous[1] * normal[1] - limit
    for point in points:
        distance = point[0] * normal[0] + point[1] * normal[1] - limit
        if (distance <= 0.0) != (previous_distance <= 0.0):
            blend = previous_distance / (previous_distance - distance)
            clipped.append(
                (
                    previous[0] + (point[0] - previous[0]) * blend,
                    previous[1] + (point[1] - previous[1]) * blend,
                )
            )
        if distance <= 0.0:
            clipped.append(point)
        previous, previous_distance = point, distance
    return clipped


def polygon_area(points):
    return (
        sum(
            point[0] * points[(index + 1) % len(points)][1]
            - points[(index + 1) % len(points)][0] * point[1]
            for index, point in enumerate(points)
        )
        * 0.5
    )


def polygon_quality(points):
    if len(points) < 3:
        return False
    for index, point in enumerate(points):
        previous, following = points[index - 1], points[(index + 1) % len(points)]
        incoming = (point[0] - previous[0], point[1] - previous[1])
        outgoing = (following[0] - point[0], following[1] - point[1])
        lengths = math.hypot(*incoming), math.hypot(*outgoing)
        cross = incoming[0] * outgoing[1] - incoming[1] * outgoing[0]
        if min(lengths) < 0.075 or cross <= 0.0:
            return False
        turn_cosine = sum(a * b for a, b in zip(incoming, outgoing)) / math.prod(
            lengths
        )
        interior = math.pi - math.acos(max(-1.0, min(1.0, turn_cosine)))
        if not math.radians(30.0) <= interior <= math.radians(160.0):
            return False
    return True


def merged_boundary(first, second):
    edges = {
        (outline[index], outline[(index + 1) % len(outline)])
        for outline in (first, second)
        for index in range(len(outline))
    }
    boundary = {edge for edge in edges if (edge[1], edge[0]) not in edges}
    next_vertex = dict(boundary)
    if len(next_vertex) != len(boundary):
        return []
    start = min(next_vertex)
    outline = [start]
    current = next_vertex[start]
    while current != start:
        outline.append(current)
        current = next_vertex[current]
    return outline


def irregular_paving_polygons(rng):
    columns, rows = round(GROUND_WIDTH / 0.56), round(GROUND_DEPTH / 0.56)
    step_x, step_y = GROUND_WIDTH / columns, GROUND_DEPTH / rows
    sites = []
    for row in range(rows + 1):
        for column in range(columns + 1):
            interior = 0 < row < rows and 0 < column < columns
            if interior and rng.random() < 0.075:
                continue
            x = -GROUND_WIDTH * 0.5 + column * step_x
            y = -GROUND_DEPTH * 0.5 + row * step_y
            if 0 < column < columns:
                x += rng.uniform(-0.32, 0.32) * step_x
            if 0 < row < rows:
                y += rng.uniform(-0.32, 0.32) * step_y
            sites.append(Vector((x, y)))
    vertices, _edges, triangles, *_ids = delaunay_2d_cdt(
        sites, [], [], 0, 0.000001, False
    )
    points = [tuple(vertex) for vertex in vertices]
    groups = {index: list(face) for index, face in enumerate(triangles)}
    sizes = {index: 1 for index in groups}
    parents = list(groups)
    neighbours = {}
    for index, face in groups.items():
        for edge_index, start in enumerate(face):
            edge = tuple(sorted((start, face[(edge_index + 1) % len(face)])))
            neighbours.setdefault(edge, []).append(index)
    adjacent = [tuple(faces) for faces in neighbours.values() if len(faces) == 2]

    def root(index):
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index

    def merge_score(first, second):
        outline = merged_boundary(groups[first], groups[second])
        polygon = [points[index] for index in outline]
        if len(outline) > 6 or not polygon_quality(polygon):
            return math.inf, outline
        area = polygon_area(polygon)
        perimeter = sum(
            math.dist(point, polygon[(index + 1) % len(polygon)])
            for index, point in enumerate(polygon)
        )
        compactness = perimeter * perimeter / area
        if not 0.07 <= area <= 0.72 or compactness > 28.0:
            return math.inf, outline
        return compactness, outline

    ranked = []
    for first, second in adjacent:
        score, _outline = merge_score(first, second)
        ranked.append((score + rng.uniform(0.0, 7.0), first, second))
    ranked.sort()
    # Removing selected shared edges changes the paving topology, not just its texture.
    for phase in range(3):
        for _score, first, second in ranked:
            first, second = root(first), root(second)
            if first == second:
                continue
            small, large = sorted((sizes[first], sizes[second]))
            if phase == 0 and large != 1:
                continue
            if phase == 1 and not (small == 1 and large <= 3):
                continue
            if phase == 2 and not (
                small >= 2 and small + large <= 4 and rng.random() < 0.12
            ):
                continue
            score, outline = merge_score(first, second)
            if not math.isfinite(score):
                continue
            groups[first] = outline
            sizes[first] += sizes[second]
            parents[second] = first
            del groups[second]
            del sizes[second]
    for outline in groups.values():
        yield [points[index] for index in outline]


def chip_corners(polygon, rng):
    result = list(polygon)
    count = rng.choices((0, 1, 2), weights=(0.25, 0.50, 0.25))[0]
    for corner in rng.sample(range(len(polygon)), count):
        point = polygon[corner]
        previous, following = polygon[corner - 1], polygon[(corner + 1) % len(polygon)]
        cut = min(
            rng.uniform(0.035, 0.090),
            math.dist(point, previous) * 0.24,
            math.dist(point, following) * 0.24,
        )
        start = tuple(
            point[axis]
            + (previous[axis] - point[axis]) * cut / math.dist(point, previous)
            for axis in range(2)
        )
        end = tuple(
            point[axis]
            + (following[axis] - point[axis]) * cut / math.dist(point, following)
            for axis in range(2)
        )
        normal = (end[1] - start[1], start[0] - end[0])
        limit = normal[0] * start[0] + normal[1] * start[1]
        result = clip_polygon(result, normal, limit)
    return result


def paving_cells(rng):
    wear_rng = random.Random(27112808)
    for polygon in irregular_paving_polygons(rng):
        pieces = [polygon]
        if rng.random() < 0.035:
            angle = rng.uniform(0.0, math.pi)
            normal = (math.cos(angle), math.sin(angle))
            limit = sum(x * normal[0] + y * normal[1] for x, y in polygon) / len(
                polygon
            )
            split = [
                clip_polygon(polygon, normal, limit - 0.002),
                clip_polygon(polygon, (-normal[0], -normal[1]), -limit - 0.002),
            ]
            if all(
                polygon_quality(piece) and polygon_area(piece) > 0.06 for piece in split
            ):
                pieces = split
        for piece in pieces:
            joint_width = rng.uniform(*JOINT_WIDTH_RANGE)
            bevel_width = rng.uniform(*BEVEL_WIDTH_RANGE)
            outline = simplify_outline(chip_corners(piece, rng))
            outline = simplify_outline(inset_outline(outline, joint_width * 0.5))
            centre = tuple(
                sum(point[axis] for point in outline) / len(outline)
                for axis in range(2)
            )
            yield PavingCell(
                centre,
                tuple((x - centre[0], y - centre[1]) for x, y in outline),
                joint_width,
                bevel_width,
                len(pieces) == 2,
                tuple(piece),
                tuple(
                    min(
                        wear_rng.uniform(0.012, 0.033),
                        math.dist(point, outline[index - 1]) * 0.20,
                        math.dist(point, outline[(index + 1) % len(outline)]) * 0.20,
                    )
                    for index, point in enumerate(outline)
                ),
                tuple(wear_rng.uniform(0.002, 0.006) for _point in outline),
                tuple(
                    math.dist(point, outline[(index + 1) % len(outline)]) > 0.32
                    and wear_rng.random() < 0.66
                    for index, point in enumerate(outline)
                ),
                (wear_rng.uniform(-0.004, 0.004), wear_rng.uniform(-0.004, 0.004)),
                wear_rng.uniform(0.0, math.tau),
                wear_rng.random() < 0.28,
            )


def mesh_object(name, geometry, surface_material):
    vertices, faces, uv_faces = geometry
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    uv_layer = mesh.uv_layers.new(name="SurfaceUV")
    for polygon, coordinates in zip(mesh.polygons, uv_faces, strict=True):
        for loop_index, uv in zip(polygon.loop_indices, coordinates, strict=True):
            uv_layer.data[loop_index].uv = uv
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(surface_material)
    return obj


def build_paving(surface_material):
    cells = list(paving_cells(random.Random(27112026)))
    uv_rng = random.Random(27112027)
    tint_rng = random.Random(27112104)
    geometry = ([], [], [])
    vertex_colors = []
    for cell in cells:
        piece, paths = stone_geometry(cell)
        append_piece(piece, cell.centre, uv_rng, geometry, SURFACE_METRES_PER_REPEAT)
        tone = STONE_TINTS[
            tint_rng.choices(range(len(STONE_TINTS)), weights=(45, 12, 12, 8, 13, 10))[
                0
            ]
        ]
        cap_outline = rounded_stone_outline(cell, cell.bevel_width)
        for vertex in piece.vertices:
            point = (vertex.co.x, vertex.co.y)
            edge_distance = min(
                segment_distance(point, start, end)
                for start, end in zip(cap_outline, cap_outline[1:] + cap_outline[:1])
            )
            wear = math.exp(-edge_distance / 0.018) * max(
                0.0, math.sin(point[0] * 17.0 + point[1] * 11.0 + cell.wear_phase)
            )
            surface = 0.88 + 0.10 * wear
            if vertex.co.z < -0.025:
                surface = 0.70
            else:
                surface *= 1.0 - 0.62 * crack_recess(point, paths) / 0.0032
            vertex_colors.append((*[channel * surface for channel in tone], 1.0))
        bpy.data.meshes.remove(piece)
    paving = mesh_object("FlagstonePaving", geometry, surface_material)
    colors = paving.data.color_attributes.new(
        name="Weathering", type="FLOAT_COLOR", domain="POINT"
    )
    colors.data.foreach_set(
        "color", np.asarray(vertex_colors, dtype=np.float32).ravel()
    )
    for polygon in paving.data.polygons:
        polygon.use_smooth = polygon.normal.z > -0.1
    editable = bmesh.new()
    editable.from_mesh(paving.data)
    editable.normal_update()
    for edge in editable.edges:
        edge.smooth = edge.calc_face_angle() < math.radians(50.0)
    editable.to_mesh(paving.data)
    editable.free()
    paving.data.update()
    paving["stone_count"] = len(cells)
    paving["stone_thickness_metres"] = STONE_THICKNESS
    paving["joint_width_range_metres"] = [
        min(cell.joint_width for cell in cells),
        max(cell.joint_width for cell in cells),
    ]
    paving["bevel_width_range_metres"] = [
        min(cell.bevel_width for cell in cells),
        max(cell.bevel_width for cell in cells),
    ]
    paving["fractured_pieces"] = sum(cell.fractured for cell in cells)
    paving["weather_cracked_stones"] = sum(cell.weather_cracked for cell in cells)
    paving["outline_side_counts"] = {
        str(count): sum(len(cell.outline) == count for cell in cells)
        for count in sorted({len(cell.outline) for cell in cells})
    }
    focus_index, focus_cell = min(
        ((index, cell) for index, cell in enumerate(cells) if cell.weather_cracked),
        key=lambda item: math.dist(item[1].centre, (0.5, -0.5)),
    )
    paving["review_focus_position"] = [*focus_cell.centre, 0.0]
    paving["review_focus_cell"] = focus_index
    return paving, cells


def surface_uv_faces(vertices, faces, repeat_metres):
    uv_faces = []
    for face in faces:
        a, b, c = [Vector(vertices[index]) for index in face[:3]]
        normal = (b - a).cross(c - a).normalized()
        coordinates = []
        for index in face:
            point = vertices[index]
            if abs(normal.z) > 0.7:
                u, v = point[0], point[1]
            elif abs(normal.x) > abs(normal.y):
                u, v = point[1], point[2]
            else:
                u, v = point[0], point[2]
            coordinates.append((u / repeat_metres, v / repeat_metres))
        uv_faces.append(coordinates)
    return uv_faces


def internal_joint_samples(cells):
    edges = set()
    junctions = set()
    for cell in cells:
        for start, end in zip(
            cell.seam_outline, cell.seam_outline[1:] + cell.seam_outline[:1]
        ):
            midpoint = ((start[0] + end[0]) * 0.5, (start[1] + end[1]) * 0.5)
            if (
                abs(midpoint[0]) >= GROUND_WIDTH * 0.5 - 0.00001
                or abs(midpoint[1]) >= GROUND_DEPTH * 0.5 - 0.00001
            ):
                continue
            edges.add(tuple(sorted((start, end))))
            junctions.update((start, end))
    samples = [
        tuple(start[axis] + (end[axis] - start[axis]) * fraction for axis in range(2))
        for start, end in edges
        for fraction in (0.10, 0.50, 0.90)
    ]
    samples.extend(
        point
        for point in junctions
        if abs(point[0]) < GROUND_WIDTH * 0.5 - 0.00001
        and abs(point[1]) < GROUND_DEPTH * 0.5 - 0.00001
    )
    return samples, len(edges), len(junctions)


def build_moss(cells, surface_material):
    half_width, half_depth = GROUND_WIDTH * 0.5, GROUND_DEPTH * 0.5
    planar = [
        Vector(point)
        for point in (
            (-half_width, -half_depth),
            (half_width, -half_depth),
            (half_width, half_depth),
            (-half_width, half_depth),
        )
    ]
    constraints = [list(range(4))]
    for cell in cells:
        outline = rounded_stone_outline(cell, -MOSS_STONE_CLEARANCE)
        indices = list(range(len(planar), len(planar) + len(outline)))
        planar.extend(
            Vector((point[0] + cell.centre[0], point[1] + cell.centre[1]))
            for point in outline
        )
        constraints.append(indices)
    points, _edges, triangles, _original, _edge_ids, face_ids = delaunay_2d_cdt(
        planar, [], constraints, 0, 0.000001, True
    )
    # Only the outer domain without any stone-face membership is the real joint network.
    triangles = [
        triangle
        for triangle, origins in zip(triangles, face_ids, strict=True)
        if origins == [0]
    ]
    used = sorted({index for triangle in triangles for index in triangle})
    remap = {original: index for index, original in enumerate(used)}
    planar = [points[index] for index in used]
    # The narrow joint triangulation stays planar; leaf relief lives in its texture normals.
    top = [(point.x, point.y, -0.0015) for point in planar]
    count = len(top)
    vertices = top + [(point.x, point.y, MOSS_ROOT_HEIGHT) for point in planar]
    top_faces = [tuple(remap[index] for index in triangle) for triangle in triangles]
    boundary = {}
    for face in top_faces:
        for a, b in zip(face, face[1:] + face[:1]):
            reverse = (b, a)
            if reverse in boundary:
                del boundary[reverse]
            else:
                boundary[(a, b)] = True
    faces = top_faces + [
        tuple(index + count for index in reversed(face)) for face in top_faces
    ]
    faces.extend((a + count, b + count, b, a) for a, b in boundary)
    geometry = (
        vertices,
        faces,
        surface_uv_faces(vertices, faces, MOSS_METRES_PER_REPEAT),
    )
    moss = mesh_object("RecessedJointMoss", geometry, surface_material)
    for polygon in moss.data.polygons[: len(top_faces)]:
        polygon.use_smooth = True
    samples, edge_count, junction_count = internal_joint_samples(cells)
    moss["joint_segment_count"] = edge_count
    moss["junction_count"] = junction_count
    moss["top_height_metres"] = max(point[2] for point in top)
    moss["shoulder_height_metres"] = min(point[2] for point in top)
    moss["bottom_height_metres"] = MOSS_ROOT_HEIGHT
    moss["stone_clearance_metres"] = MOSS_STONE_CLEARANCE
    return moss, samples


def build_foundation():
    foundation_material, _principled = material(
        "RecessedStoneFoundation", (0.17, 0.16, 0.145), 0.98
    )
    # The recessed soil bed supports the moss roots inside the real joints.
    bpy.ops.mesh.primitive_cube_add(
        size=1.0, location=(0.0, 0.0, FOUNDATION_TOP - FOUNDATION_DEPTH * 0.5)
    )
    foundation = bpy.context.object
    foundation.name = "RecessedStoneFoundation"
    foundation.dimensions = (GROUND_WIDTH + 0.1, GROUND_DEPTH + 0.1, FOUNDATION_DEPTH)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    foundation.data.materials.append(foundation_material)
    return foundation


def world_anchor(pixel):
    return Vector(
        (
            (pixel[0] - CANVAS[0] * 0.5) / PIXELS_PER_METRE,
            (CANVAS[1] * 0.5 - pixel[1]) / GROUND_PIXELS_PER_METRE,
            0.0,
        )
    )


def build_camera():
    scene = bpy.context.scene
    camera_data = bpy.data.cameras.new("BattleCamera")
    camera_data.type = "ORTHO"
    camera_data.sensor_fit = "HORIZONTAL"
    camera_data.ortho_scale = CANVAS[0] / PIXELS_PER_METRE
    camera_data.clip_start = 0.1
    camera_data.clip_end = 100.0
    camera = bpy.data.objects.new("BattleCamera", camera_data)
    bpy.context.collection.objects.link(camera)
    distance = 32.0
    camera.location = (
        0.0,
        -distance * math.cos(ELEVATION),
        distance * math.sin(ELEVATION),
    )
    camera.rotation_euler = (-camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = camera
    for name, pixel in ANCHORS.items():
        anchor = bpy.data.objects.new("Anchor_" + name, None)
        anchor.location = world_anchor(pixel)
        anchor["canvas_position"] = list(pixel)
        bpy.context.collection.objects.link(anchor)
    camera["canvas_width"] = CANVAS[0]
    camera["canvas_height"] = CANVAS[1]
    camera["godot_keep_height_size"] = CANVAS[1] / PIXELS_PER_METRE
    return camera


def build_lighting():
    world = bpy.data.worlds.new("CoolNightmarketAmbient")
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.18, 0.22, 0.33, 1.0)
    background.inputs["Strength"].default_value = 0.85
    bpy.context.scene.world = world
    light_data = bpy.data.lights.new("WarmUpperLeftKey", "SUN")
    light_data.energy = 2.0
    light_data.color = (1.0, 0.82, 0.65)
    light_data.angle = math.radians(8.0)
    key = bpy.data.objects.new("WarmUpperLeftKey", light_data)
    key.location = (-8.0, -5.0, 14.0)
    key.rotation_euler = (-key.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(key)


def verify_geometry(paving, camera, moss, joint_samples):
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    camera_checks = []
    for name, pixel in ANCHORS.items():
        projection = world_to_camera_view(scene, camera, world_anchor(pixel))
        actual = (projection.x * CANVAS[0], (1.0 - projection.y) * CANVAS[1])
        error = math.dist(actual, pixel)
        assert error < 0.01, (name, actual, pixel)
        camera_checks.append(
            {
                "anchor": name,
                "expected_pixels": list(pixel),
                "projected_pixels": list(actual),
                "error_pixels": error,
                "blender_position": list(world_anchor(pixel)),
            }
        )
    base = world_to_camera_view(scene, camera, Vector((0.0, 0.0, 0.0)))
    head = world_to_camera_view(scene, camera, Vector((0.0, 0.0, ACTOR_HEIGHT_METRES)))
    actor_height = (head.y - base.y) * CANVAS[1]
    assert abs(actor_height - ACTOR_HEIGHT_PIXELS) < 0.01, actor_height
    non_manifold = 0
    paving_volume = 0.0
    mesh_counts = []
    for obj in scene.objects:
        if obj.type == "MESH":
            mesh = obj.data
            editable = bmesh.new()
            editable.from_mesh(mesh)
            mesh_non_manifold = sum(not edge.is_manifold for edge in editable.edges)
            volume = editable.calc_volume(signed=True)
            editable.free()
            assert mesh_non_manifold == 0, (obj.name, mesh_non_manifold)
            assert volume > 0.0, (obj.name, volume)
            non_manifold += mesh_non_manifold
            if obj == paving:
                paving_volume = volume
            mesh.calc_loop_triangles()
            geometry_degenerate = 0
            uv_degenerate = 0
            reversed_normals = 0
            uv_data = mesh.uv_layers.active.data
            for triangle in mesh.loop_triangles:
                points = [mesh.vertices[index].co for index in triangle.vertices]
                cross = (points[1] - points[0]).cross(points[2] - points[0])
                geometry_degenerate += cross.length_squared < 1e-16
                coordinates = [uv_data[index].uv for index in triangle.loops]
                edge_a = coordinates[1] - coordinates[0]
                edge_b = coordinates[2] - coordinates[0]
                uv_degenerate += abs(edge_a.x * edge_b.y - edge_a.y * edge_b.x) < 1e-10
                reversed_normals += any(
                    cross.dot(mesh.corner_normals[index].vector) < -1e-10
                    for index in triangle.loops
                )
            assert geometry_degenerate == 0, (obj.name, geometry_degenerate)
            assert uv_degenerate == 0, (obj.name, uv_degenerate)
            assert reversed_normals == 0, (obj.name, reversed_normals)
            mesh_counts.append(
                {
                    "name": obj.name,
                    "vertices": len(mesh.vertices),
                    "triangles": len(mesh.loop_triangles),
                    "degenerate_geometry_triangles": geometry_degenerate,
                    "degenerate_uv_triangles": uv_degenerate,
                    "reversed_normals": reversed_normals,
                    "non_manifold_edges": mesh_non_manifold,
                    "volume_cubic_metres": volume,
                    "dimensions_metres": list(obj.dimensions),
                }
            )
    assert sum(item["triangles"] for item in mesh_counts) < 180000
    paving.data.calc_loop_triangles()
    stone_tree = BVHTree.FromPolygons(
        [vertex.co for vertex in paving.data.vertices],
        [triangle.vertices for triangle in paving.data.loop_triangles],
        all_triangles=True,
    )
    moss_samples = [vertex.co.copy() for vertex in moss.data.vertices]
    moss_samples.extend(polygon.center.copy() for polygon in moss.data.polygons)
    covered_moss_samples = sum(
        stone_tree.ray_cast(
            point + Vector((0.0, 0.0, 0.00001)), Vector((0.0, 0.0, 1.0)), 0.20
        )[0]
        is not None
        for point in moss_samples
    )
    assert covered_moss_samples == 0, covered_moss_samples
    moss.data.calc_loop_triangles()
    moss_tree = BVHTree.FromPolygons(
        [vertex.co for vertex in moss.data.vertices],
        [triangle.vertices for triangle in moss.data.loop_triangles],
        all_triangles=True,
    )
    uncovered_joint_samples = [
        point
        for point in joint_samples
        if moss_tree.ray_cast(Vector((*point, 0.10)), Vector((0.0, 0.0, -1.0)), 0.20)[0]
        is None
    ]
    assert not uncovered_joint_samples, uncovered_joint_samples[:8]
    editable = bmesh.new()
    editable.from_mesh(moss.data)
    remaining = set(editable.verts)
    components = 0
    while remaining:
        stack = [remaining.pop()]
        components += 1
        while stack:
            vertex = stack.pop()
            for edge in vertex.link_edges:
                neighbour = edge.other_vert(vertex)
                if neighbour in remaining:
                    remaining.remove(neighbour)
                    stack.append(neighbour)
    editable.free()
    assert components == 1, components
    return {
        "stage": "production_ground_camera_lighting",
        "tripo_models_included": False,
        "runtime_integrated": False,
        "canvas": list(CANVAS),
        "elevation_degrees": math.degrees(ELEVATION),
        "pixels_per_metre": PIXELS_PER_METRE,
        "ground_pixels_per_metre": GROUND_PIXELS_PER_METRE,
        "actor_height_metres": ACTOR_HEIGHT_METRES,
        "actor_projected_height_pixels": actor_height,
        "blender_horizontal_ortho_scale": camera.data.ortho_scale,
        "godot_keep_height_size": CANVAS[1] / PIXELS_PER_METRE,
        "stone_count": paving["stone_count"],
        "stone_thickness_metres": STONE_THICKNESS,
        "paving_pattern": "jittered_delaunay_shared_edge_convex_flagstone_merges",
        "outline_side_counts": dict(paving["outline_side_counts"]),
        "joint_width_range_metres": list(paving["joint_width_range_metres"]),
        "bevel_width_range_metres": list(paving["bevel_width_range_metres"]),
        "bevel_construction": "rounded_worn_outlines_with_two_curved_shoulder_rings",
        "fractured_pieces": paving["fractured_pieces"],
        "weather_cracked_stones": paving["weather_cracked_stones"],
        "weathering": "uneven_tops_rounded_chipped_edges_carved_branching_fissures_and_vertex_patina",
        "minimum_outline_edge_metres": MIN_STONE_EDGE,
        "non_manifold_edges": non_manifold,
        "normal_validation": "rendered_corner_normals",
        "paving_volume_cubic_metres": paving_volume,
        "moss": {
            "joint_segment_count": moss["joint_segment_count"],
            "junction_count": moss["junction_count"],
            "placement": "constrained_delaunay_complement_of_all_actual_stone_silhouettes",
            "density": "continuous_fill_in_every_internal_joint_and_junction",
            "connected_components": components,
            "top_height_metres": moss["top_height_metres"],
            "shoulder_height_metres": moss["shoulder_height_metres"],
            "bottom_height_metres": moss["bottom_height_metres"],
            "stone_clearance_metres": moss["stone_clearance_metres"],
            "soil_bed_top_height_metres": FOUNDATION_TOP,
            "root_depth_in_soil_metres": FOUNDATION_TOP - moss["bottom_height_metres"],
            "opaque": True,
            "metallic": 0.0,
            "emission": 0.0,
            "placement_samples": len(moss_samples),
            "samples_covered_by_stones": covered_moss_samples,
            "joint_coverage_samples": len(joint_samples),
            "uncovered_joint_samples": len(uncovered_joint_samples),
            "uv_layout": "continuous_world_metres_with_leaf_cluster_relief",
        },
        "meshes": mesh_counts,
        "camera_checks": camera_checks,
        "maps": {
            "base_color": f"textures/flagstone-basecolor-{ASSET_VERSION}.png",
            "normal": f"textures/flagstone-normal-{ASSET_VERSION}.png",
            "roughness": f"textures/flagstone-roughness-{ASSET_VERSION}.png",
            "moss_base_color": f"textures/moss-basecolor-{ASSET_VERSION}.png",
            "moss_normal": f"textures/moss-normal-{ASSET_VERSION}.png",
            "moss_roughness": f"textures/moss-roughness-{ASSET_VERSION}.png",
            "relief_source": "actual_generated_albedo_strata_fissures_and_leaf_clusters",
            "stone_repeat_metres": SURFACE_METRES_PER_REPEAT,
            "moss_repeat_metres": MOSS_METRES_PER_REPEAT,
            "stone_vertex_color_tones": [list(tint) for tint in STONE_TINTS],
        },
        "material_contracts": [
            {
                "name": "BlueGrayWeatheredFlagstone",
                "base_color_factor": [1.0, 1.0, 1.0, 1.0],
                "roughness_factor": 1.0,
                "normal_strength": 1.0,
                "roughness_texture": True,
                "vertex_color_attribute": "Weathering",
            },
            {
                "name": "ForestGreenJointMoss",
                "base_color_factor": [0.72, 1.0, 0.84, 1.0],
                "roughness_factor": 1.0,
                "normal_strength": 1.0,
                "roughness_texture": True,
                "vertex_color_attribute": None,
            },
            {
                "name": "RecessedStoneFoundation",
                "base_color_factor": [0.17, 0.16, 0.145, 1.0],
                "roughness_factor": 0.98,
                "normal_strength": None,
                "roughness_texture": False,
                "vertex_color_attribute": None,
            },
        ],
        "world_export_note": "glTF does not export the Blender world; native integration must author the matching cool ambient environment.",
    }


def load_base_color(source_image, textures, filename):
    destination = textures / f"{filename}-{ASSET_VERSION}.png"
    shutil.copyfile(source_image, destination)
    image = bpy.data.images.load(str(destination))
    image.name = destination.stem
    image.colorspace_settings.name = "sRGB"
    image.pack()
    return image


def main():
    args = parse_args()
    source_image = args.stone_image.resolve(strict=True)
    moss_image = args.moss_image.resolve(strict=True)
    textures = SOURCE / "textures"
    textures.mkdir(exist_ok=True)
    review = SOURCE / "review"
    review.mkdir(exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "NightmarketEnvironment"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.resolution_x, scene.render.resolution_y = CANVAS
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.35
    color = load_base_color(source_image, textures, "flagstone-basecolor")
    moss_color = load_base_color(moss_image, textures, "moss-basecolor")
    normal, roughness = surface_relief_maps(
        color, textures, "flagstone", SURFACE_METRES_PER_REPEAT
    )
    moss_normal, moss_roughness = surface_relief_maps(
        moss_color, textures, "moss", MOSS_METRES_PER_REPEAT, moss=True
    )
    print("PLAZA_MAPS_READY", flush=True)
    paving, cells = build_paving(stone_material(color, normal, roughness))
    print("PLAZA_STONES_READY", paving["stone_count"], flush=True)
    moss, joint_samples = build_moss(
        cells, moss_material(moss_color, moss_normal, moss_roughness)
    )
    print("PLAZA_CONTINUOUS_MOSS_READY", moss["joint_segment_count"], flush=True)
    build_foundation()
    camera = build_camera()
    build_lighting()
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    report = verify_geometry(paving, camera, moss, joint_samples)
    report["image_contracts"] = [
        {
            "name": image.name,
            "resolution": list(image.size),
            "file": "textures/" + Path(image.filepath_raw).name,
        }
        for image in (color, normal, roughness, moss_color, moss_normal, moss_roughness)
    ]
    report["source_image"] = str(source_image)
    report["moss_source_image"] = str(moss_image)
    report["art_direction_reference"] = str(
        SOURCE.parents[2]
        / "direction/slot-redesign-20261127/concepts/open-battle-v4.png"
    )
    blend_path = SOURCE / f"plaza-structure-{ASSET_VERSION}.blend"
    glb_path = SOURCE / f"plaza-structure-{ASSET_VERSION}.glb"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        export_cameras=True,
        export_lights=True,
        export_extras=True,
        export_animations=False,
        export_vertex_color="MATERIAL",
    )
    report["blend_path"] = str(blend_path)
    report["glb_path"] = str(glb_path)
    report["glb_bytes"] = glb_path.stat().st_size
    (review / f"plaza-geometry-{ASSET_VERSION}-qa.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print("PLAZA_STRUCTURE_RESULT " + json.dumps(report))


if __name__ == "__main__":
    main()

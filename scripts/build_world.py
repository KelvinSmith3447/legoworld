import bpy
import math
import os

DURATION_SECONDS = 60
FPS = 24
OUTPUT_WIDTH = 1920
OUTPUT_HEIGHT = 1080
TOTAL_FRAMES = DURATION_SECONDS * FPS

# ---------- Setup ----------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.frame_start = 1
scene.frame_end = TOTAL_FRAMES
scene.render.fps = FPS
scene.render.resolution_x = OUTPUT_WIDTH
scene.render.resolution_y = OUTPUT_HEIGHT
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
scene.view_settings.look = 'Medium High Contrast'

# ---------- Helpers ----------
def material(name, color, roughness=0.35, metallic=0.0):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    return mat

RED = material('Bright Red', (0.8, 0.02, 0.02))
BLUE = material('Bright Blue', (0.02, 0.28, 0.9))
YELLOW = material('Bright Yellow', (1.0, 0.65, 0.02))
GREEN = material('Bright Green', (0.05, 0.55, 0.12))
WHITE = material('White', (0.95, 0.95, 0.95))
BLACK = material('Black', (0.02, 0.02, 0.02))
SKIN = material('Warm Skin', (0.95, 0.55, 0.25))
GRAY = material('Light Gray', (0.55, 0.55, 0.58))
DARK_GRAY = material('Dark Gray', (0.12, 0.13, 0.14))
ROAD = material('Road', (0.10, 0.11, 0.12))
WATER = material('Water', (0.03, 0.35, 0.65), roughness=0.15)
GLOW = material('Portal Glow', (0.18, 0.55, 1.0), roughness=0.2, metallic=0.1)


def cube(name, location, scale, mat, bevel=0.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new('Brick edges', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    return obj


def cylinder(name, location, radius, depth, mat, vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    obj.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    return obj


def torus(name, location, major_radius, minor_radius, mat, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=48,
        minor_segments=12,
        location=location,
        major_radius=major_radius,
        minor_radius=minor_radius,
        rotation=rotation,
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def parent_empty(name, location):
    empty = bpy.data.objects.new(name, None)
    empty.location = location
    bpy.context.collection.objects.link(empty)
    return empty

# ---------- World ----------
cube('Grass base', (0, 0, -0.35), (24, 24, 0.7), GREEN, 0.15)
cube('Road', (0, 0, 0.05), (24, 5.2, 0.1), ROAD, 0.02)
cube('Sidewalk North', (0, 3.2, 0.12), (24, 1.2, 0.24), GRAY, 0.05)
cube('Sidewalk South', (0, -3.2, 0.12), (24, 1.2, 0.24), GRAY, 0.05)

# Road lane markings
for x in range(-10, 11, 2):
    cube('Lane marker', (x, 0, 0.12), (1.0, 0.12, 0.05), YELLOW, 0.02)

# Buildings
for i, (x, y, w, d, h, mat) in enumerate([
    (-8.5, 5.2, 4.0, 3.0, 5.5, RED),
    (-3.5, 5.5, 3.2, 3.2, 7.0, BLUE),
    (2.0, 5.4, 4.2, 3.0, 4.8, YELLOW),
    (7.5, 5.2, 4.0, 3.2, 6.4, RED),
    (-9.0, -5.2, 4.0, 3.0, 6.0, BLUE),
    (-3.8, -5.4, 3.5, 3.2, 4.2, YELLOW),
    (2.0, -5.3, 4.0, 3.0, 7.0, RED),
    (7.8, -5.4, 4.2, 3.2, 5.0, BLUE),
]):
    cube('Building', (x, y, h / 2), (w, d, h), mat, 0.12)
    cube('Roof', (x, y, h + 0.25), (w + 0.2, d + 0.2, 0.5), WHITE, 0.08)

    for wx in (-w * 0.25, w * 0.25):
        for wz in (h * 0.35, h * 0.65):
            cube('Window', (x + wx, y - d / 2 - 0.02, wz), (0.75, 0.08, 0.75), SKY if False else GLOW, 0.05)

# Trees
for x, y in [(-11.5, 3.8), (-11.5, -3.8), (11.5, 3.8), (11.5, -3.8), (-6.5, -3.8), (6.5, 3.8)]:
    cylinder('Tree trunk', (x, y, 0.9), 0.30, 1.8, DARK_GRAY)
    for z, radius in [(1.9, 1.25), (2.55, 1.05)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=radius, location=(x, y, z))
        sphere = bpy.context.object
        sphere.name = 'Round tree crown'
        sphere.scale.z = 0.75
        sphere.data.materials.append(GREEN)

# Portal
portal = parent_empty('Portal', (0, 2.8, 0))
torus('Portal ring', (0, 2.8, 2.0), 1.55, 0.22, GLOW, rotation=(math.pi / 2, 0, 0))
cylinder('Portal energy', (0, 2.73, 2.0), 1.32, 0.10, GLOW, vertices=48).rotation_euler.x = math.pi / 2

# Characters

def character(name, x, y, body_mat, leg_mat, hair_mat):
    root = parent_empty(name, (x, y, 0))

    left_leg = cube(name + ' left leg', (x - 0.38, y, 0.55), (0.65, 0.70, 1.1), leg_mat, 0.08)
    right_leg = cube(name + ' right leg', (x + 0.38, y, 0.55), (0.65, 0.70, 1.1), leg_mat, 0.08)
    torso = cube(name + ' torso', (x, y, 1.75), (1.55, 0.85, 1.35), body_mat, 0.12)

    left_arm = cube(name + ' left arm', (x - 1.05, y, 1.75), (0.45, 0.55, 1.45), body_mat, 0.12)
    right_arm = cube(name + ' right arm', (x + 1.05, y, 1.75), (0.45, 0.55, 1.45), body_mat, 0.12)
    left_hand = cylinder(name + ' left hand', (x - 1.05, y, 1.05), 0.28, 0.35, SKIN)
    right_hand = cylinder(name + ' right hand', (x + 1.05, y, 1.05), 0.28, 0.35, SKIN)

    head = cylinder(name + ' head', (x, y, 2.75), 0.72, 1.05, SKIN)
    hair = cylinder(name + ' hair', (x, y, 3.28), 0.75, 0.28, hair_mat)

    # Eyes and smile
    cube(name + ' left eye', (x - 0.20, y - 0.71, 2.82), (0.10, 0.04, 0.10), BLACK, 0.02)
    cube(name + ' right eye', (x + 0.20, y - 0.71, 2.82), (0.10, 0.04, 0.10), BLACK, 0.02)

    return root, torso, left_arm, right_arm, left_leg, right_leg, head

hero = character('Hero', -5.0, -0.8, RED, BLUE, YELLOW)
friend = character('Friend', 5.0, -1.2, BLUE, RED, BROWN if 'BROWN' in globals() else BLACK)

# ---------- Lights ----------
bpy.ops.object.light_add(type='AREA', location=(-8, -8, 12))
key = bpy.context.object
key.name = 'Key light'
key.data.energy = 1100
key.data.color = (1.0, 0.82, 0.65)
key.data.shape = 'DISK'
key.data.size = 8

bpy.ops.object.light_add(type='AREA', location=(8, 6, 10))
fill = bpy.context.object
fill.name = 'Fill light'
fill.data.energy = 900
fill.data.color = (0.55, 0.70, 1.0)
fill.data.size = 6

# Sun
bpy.ops.object.light_add(type='SUN', location=(0, 0, 15))
sun = bpy.context.object
sun.rotation_euler = (math.radians(35), 0, math.radians(-25))
sun.data.energy = 2.0

# ---------- Camera ----------
bpy.ops.object.camera_add(location=(-16, -19, 10))
camera = bpy.context.object
camera.name = 'Animated camera'
camera.data.lens = 38
scene.camera = camera


def point_camera(obj, target):
    direction = target - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

# Keyframes
for frame in (1, 120, 288, 480, 672, 912, 1152, 1344, 1440):
    scene.frame_set(frame)

    if frame <= 120:
        camera.location = (-16, -19, 10)
        target = (-0.5, 0, 2.2)
    elif frame <= 288:
        camera.location = (-13, -13, 7)
        target = (0, 1.5, 2.0)
    elif frame <= 480:
        camera.location = (-8, -8, 5)
        target = (0, 1.5, 2.0)
    elif frame <= 672:
        camera.location = (8, -9, 5.5)
        target = (0, 1.5, 2.0)
    elif frame <= 912:
        camera.location = (5, -7, 4.5)
        target = (0, 2.0, 2.0)
    elif frame <= 1152:
        camera.location = (-5, -7, 4.5)
        target = (0, 2.0, 2.0)
    else:
        camera.location = (0, -11, 5.2)
        target = (0, 1.5, 2.5)

    point_camera(camera, bpy.mathutils.Vector(target))
    camera.keyframe_insert(data_path='location', frame=frame)
    camera.keyframe_insert(data_path='rotation_euler', frame=frame)

# Character motion
hero_objects = [obj for obj in bpy.data.objects if obj.name.startswith('Hero')]
friend_objects = [obj for obj in bpy.data.objects if obj.name.startswith('Friend')]

for frame in (1, 288, 480, 672, 912, 1152, 1344, 1440):
    for obj in hero_objects:
        scene.frame_set(frame)
        if frame < 480:
            obj.location.x -= 0.003
        if 912 <= frame <= 1152:
            obj.rotation_euler.y = math.sin(frame / 12) * 0.08
        obj.keyframe_insert(data_path='rotation_euler', frame=frame)
        obj.keyframe_insert(data_path='location', frame=frame)

    for obj in friend_objects:
        scene.frame_set(frame)
        if frame >= 480:
            obj.location.x -= 0.005
        obj.keyframe_insert(data_path='location', frame=frame)

# Portal pulse
portal_objects = [bpy.data.objects.get('Portal ring'), bpy.data.objects.get('Portal energy')]
for frame in range(1, TOTAL_FRAMES + 1, 12):
    scene.frame_set(frame)
    scale = 1.0 + 0.12 * math.sin(frame / 12)
    for obj in portal_objects:
        if obj:
            obj.scale = (scale, scale, scale)
            obj.keyframe_insert(data_path='scale', frame=frame)

# World color management
scene.world = bpy.data.worlds.new('Sky')
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.28, 0.65, 1.0, 1)
bg.inputs['Strength'].default_value = 0.55

# Ground shadow quality
scene.eevee.taa_render_samples = 64
scene.camera.data.dof.use_dof = False

# Output
repo_dir = os.path.abspath(os.path.join(os.path.dirname(bpy.data.filepath or os.getcwd()), '..'))
output_dir = os.path.join(repo_dir, 'output')
os.makedirs(output_dir, exist_ok=True)
scene.render.filepath = os.path.join(output_dir, 'lego_world.mp4')

scene.frame_set(1)

# Render animation
bpy.ops.render.render(animation=True)
print('Rendered:', scene.render.filepath)

#!/usr/bin/env python3
"""Render Blender plates or frames.
  render.py PROJECT OUT SHOT PASS [--scale .4] [--spp 24]            one plate: depth, moon, ember, or a light's name
  render.py PROJECT OUT SHOT all  [--scale 1] [--spp 32]             every plate of the shot, one after another
  render.py PROJECT OUT SHOT frames --range 0 48 [--step 1]          real frames (Shot(animated=True)); set.animate(shot, f) moves things
Finished files are skipped, so the same command resumes."""
import argparse, os, sys, time, subprocess, warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for a in ('project', 'out', 'shot', 'what'): ap.add_argument(a)
ap.add_argument('--scale', type=float, default=1.); ap.add_argument('--spp', type=int, default=32); ap.add_argument('--range', type=int, nargs=2); ap.add_argument('--step', type=int, default=1)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
if a.what.startswith('depth'): a.scale = 1.      # comp needs exact per-pixel distances
from cine import core
film = core.load_film(a.project); shot = film.SHOTS[a.shot]
if a.what == 'all':
    bad = 0
    for p in ['depth']+[l.name for l in shot.lights]+list(getattr(film, 'EXTRA_PASSES', ['moon', 'ember'])):
        if os.path.exists(f'{a.out}/{a.shot}_{p}.exr'): print('have', p, flush=True); continue
        t = time.time(); r = subprocess.run([sys.executable, __file__, a.project, a.out, a.shot, p, '--scale', str(a.scale), '--spp', str(a.spp)]).returncode; bad |= r; print(p, 'FAILED' if r else 'ok', f'{time.time()-t:.0f}s', flush=True)
    sys.exit(bad)
import bpy, numpy as np
from mathutils import Matrix
from cine import kit
kit.PASS = 'beauty' if a.what == 'frames' else a.what
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
import importlib; setm = importlib.import_module('set'); setm.build(kit, film, a.shot, a.what)
co = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(co); S.camera = co
def camera(c, dof=True):
    co.matrix_world = Matrix(((c.r[0], c.u[0], -c.f[0], c.pos[0]), (c.r[1], c.u[1], -c.f[1], c.pos[1]), (c.r[2], c.u[2], -c.f[2], c.pos[2]), (0, 0, 0, 1))); d = co.data; d.lens = c.lens; d.sensor_width = 36; D = float(np.linalg.norm(c.tgt-c.pos)); d.clip_start = D*.01; d.clip_end = D*400
    d.dof.use_dof = dof and shot.focus is not None
    if d.dof.use_dof: d.dof.focus_distance = float((np.asarray(shot.focus)-c.pos)@c.f); d.dof.aperture_fstop = shot.fstop
r, cy = S.render, S.cycles; r.engine = 'CYCLES'; cy.samples = a.spp; cy.use_denoising = a.spp > 1; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transparent_max_bounces = 8; cy.sample_clamp_indirect = 4; cy.caustics_reflective = cy.caustics_refractive = False; r.use_persistent_data = True; S.view_settings.view_transform = 'Standard'
im = r.image_settings
if hasattr(im, 'media_type'): im.media_type = 'IMAGE'
im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.color_mode = 'RGB'; im.exr_codec = 'DWAA'
def go(path, c): r.resolution_x, r.resolution_y, r.resolution_percentage = int(c.w*a.scale), int(c.h*a.scale), 100; r.filepath = path; bpy.ops.render.render(write_still=True)
if a.what == 'frames':
    lo, hi = a.range or (0, shot.frames); r.use_motion_blur = True; r.motion_blur_shutter = .5
    for f in range(lo, hi, a.step):
        p = f'{a.out}/{a.shot}_{f:04d}.exr'
        if os.path.exists(p): continue
        S.frame_set(f); setm.animate(a.shot, f); c = shot.cam(f); camera(c); go(p, c); print('frame', f, flush=True)
    sys.exit()
c = shot.plate_cam()
if a.what.startswith('depth'):          # one centred sample, no blur: exact distances
    camera(c, False); cy.samples = 1; cy.use_denoising = False; cy.pixel_filter_type = 'BOX'; cy.filter_width = .01; S.view_layers[0].use_pass_z = True
    if hasattr(im, 'media_type'): im.media_type = 'MULTI_LAYER_IMAGE'
    else: im.file_format = 'OPEN_EXR_MULTILAYER'
    im.color_depth = '32'; im.exr_codec = 'ZIP'
else:
    camera(c)
    for l in shot.lights:
        if l.name == a.what: kit.point(l.name, l.pos, l.watts, l.radius, l.color)
    if a.what == 'moon': (setm.moon(kit, a.shot) if hasattr(setm, 'moon') else kit.moon())
go(f'{a.out}/{a.shot}_{a.what}.exr', c); print('ok', a.shot, a.what)

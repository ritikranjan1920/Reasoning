# GNM dot head

A 3D cyborg head made of about 189,000 tiny coloured dots, fitted with
[Google GNM Head v4](https://github.com/google/GNM) from six drawn views.

- `index.html`: interactive viewer. Open it in any browser; it needs no server.
- `dot_head.ply`: the coloured point cloud with normals (Blender, MeshLab, CloudCompare). Units are metres.
- `dot_head_gnm.npz`: GNM `identity` (253) and `expression` (383), plus each dot's
  GNM triangle, barycentric weights, inward depth and colour. The glasses and earbud are `prop_*`.
- `pipeline/`: the scripts that made it.

## Drive the dots with GNM

```python
import numpy as np
from gnm.shape import gnm_numpy as G

z = np.load("dot_head_gnm.npz")
gnm = G.GNM.from_remote(version=G.GNMMajorVersion.V4, variant=G.GNMVariant.HEAD)
v = gnm(identity=z["identity"], expression=z["expression"])  # change expression / rotations here
dots = (v[gnm.triangles[z["dot_triangle"]]] * z["dot_barycentric"][..., None]).sum(1)
# dot_depth is how far to push each dot inward along the surface normal (the gear bay).
```

## Rebuild

Install GNM with its `predict` extra plus `numba` (Python 3.12). In `pipeline/`, put the
five face views in `face/1.jpg` to `face/5.jpg` and the back view in `back.jpg`, then run:

```bash
python fit.py face fit.pkl
python refine.py && python props.py && python build.py && python pack.py && python export.py ..
```

`pack.py` writes `data.json`; paste it over `/*DATA*/` in `viewer.html` to get `index.html`.
The masks and glasses points in `props.py` and `build.py` are specific to these six drawings.

The drawings disagree about which side the gears and earbud are on. This head follows
views 2 to 5: gears and earbud on the head's own right, golden eye on its left.

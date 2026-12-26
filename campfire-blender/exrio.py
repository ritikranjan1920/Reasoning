import OpenEXR,numpy as np
def read(p):
    """RGB image as (h,w,3), or for a depth render the planar Z channel as (h,w)."""
    with OpenEXR.File(p) as f:
        for part in f.parts:
            for k,c in part.channels.items():
                if k.endswith('Depth.Z'): return c.pixels.astype(np.float32)
        c=f.channels()
        for k in ('RGB','RGBA'):
            if k in c: return c[k].pixels[...,:3].astype(np.float32)
    raise ValueError(p)

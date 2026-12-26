import OpenEXR,numpy as np
def read(p):
    with OpenEXR.File(p) as f:
        c=f.channels()
        for k in ('RGB','RGBA'):
            if k in c: return c[k].pixels[...,:3].astype(np.float32)
        ks=list(c); return {k:c[k].pixels.astype(np.float32) for k in ks}

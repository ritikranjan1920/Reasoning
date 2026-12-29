"""Fit one GNM head identity to several views of the same person."""
import sys, time, pickle
import numpy as np, jax
from absl import logging; logging.set_verbosity(logging.INFO)
from gnm.prediction import gnm_loader
from gnm.prediction.fitter import collection as C, first_order_fitter, forward, parameters as P, sample_data_loader
from gnm.prediction.fitter.losses import face_losses
from gnm.prediction.fitter.processors import box, gmr as gmrp, intrinsics, landmark_weights, landmarks as lmp, pipeline, pnp_initializer
from gnm.prediction.fitter.scenarios import collection_builder, presets
from gnm.prediction.models import catalog
from gnm.prediction.predictors import gmr, landmarks
from gnm.prediction.predictors.detectors import iterative_detector
from gnm.shape import gnm_jax, gnm_numpy
V,H=gnm_numpy.GNMMajorVersion.V4,gnm_numpy.GNMVariant.HEAD
t=time.time()
s=sample_data_loader.load_sample(sys.argv[1]); print(s.scenario,s.images.shape,flush=True)
lm=landmarks.LandmarkModel.from_remote(version=V,variant=H,preset=catalog.LandmarkModelPreset.VIT_LARGE)
gm=gmr.GMRModel.from_remote(version=V,variant=H,preset=catalog.GMRModelPreset.VIT_LARGE,signature='inference_with_camera_to_image')
g=gnm_loader.load_gnm_from_remote(gnm_numpy.GNM,version=V,variant=H); gj=gnm_jax.GNM.from_gnm(g)
print('models',time.time()-t,flush=True)
b=collection_builder.CollectionBuilder.from_scenario(s.scenario,gnm_np=g,image_processor=s.image_processor)
fit=first_order_fitter.FirstOrderFitter(stages=presets.presets_for_scenario(s.scenario),
  forward_fn=lambda parameters,collection:forward.landmark_fitting_forward(gnm_jnp=gj,parameters=parameters,collection=collection),
  losses=face_losses.build_face_loss(gnm_np=g),verbose=True)
p=pipeline.ProcessorPipeline(processors=(b.processors[0],
  box.IndependentImageBoxProcessor(detector=iterative_detector.IterativeDetector(model=lm)),
  lmp.DenseLandmarksProcessor(model=lm,refinement_steps=0),*b.processors[1:],
  landmark_weights.OutOfFrameWeightsProcessor(),intrinsics.IntrinsicsFromImageSizeProcessor(),
  gmrp.GMRProcessor(model=gm,gnm_np=g),pnp_initializer.GNMPnPInitializer(gnm_np=g),fit))
obs,par=p.process(C.Collection(),P.FittingParameters())
print('fit',time.time()-t,flush=True)
print(jax.tree.map(np.shape,par)); print(jax.tree.map(np.shape,obs))
pickle.dump(jax.tree.map(np.asarray,(obs,par)),open(sys.argv[2],'wb'))

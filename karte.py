import OpenEXR,numpy as np,os
D=os.path.dirname(os.path.abspath(__file__));np.save(D+'/berg/karte.npy',OpenEXR.File(D+'/berg/karte.exr').channels()['RGBA'].pixels.astype(np.float16))

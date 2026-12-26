import form,deliver,numpy as np
from pathlib import Path
deliver.save(form.build(),np.load('tmp/body.npz'),Path('tmp/ash.jpg').read_bytes())

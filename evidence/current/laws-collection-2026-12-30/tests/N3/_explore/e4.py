import sys
print(sys.version)
import numpy as np
print(np.__version__)
a = np.arange(0, 5, dtype=np.int64)
print((a % 3).tolist())

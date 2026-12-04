import numpy as np

from core.ant_algorithm import run_aco
from config import ACO_CONFIG


# Hocanin derste kullandigi ornek matris
mesafe = np.array([
    [np.inf, 4, 15, 1],
    [4, np.inf, 2, 5],
    [15, 2, np.inf, 3],
    [1, 5, 3, np.inf]
])

en_iyi_yol, en_iyi_mesafe, iterasyon_iyileri = run_aco(
    mesafe,
    **ACO_CONFIG
)

print("\nTEST SONUCU")
print("En iyi yol:", en_iyi_yol)
print("En kısa mesafe:", en_iyi_mesafe)
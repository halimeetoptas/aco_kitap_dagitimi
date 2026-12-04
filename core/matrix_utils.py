import numpy as np


def hesapla_cekicilik(mesafe):

    cekicilik = np.zeros_like(mesafe)

    with np.errstate(divide="ignore"):

        cekicilik = 1 / mesafe
        cekicilik[mesafe == np.inf] = 0

    return cekicilik
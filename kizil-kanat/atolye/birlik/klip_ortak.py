"""Döngü sinüsleri ve açı -> dönüş: insan ve hayvan klipleri ortak kullanır"""
from ortak import *
S_ = lambda n, k=1, f=0.: np.sin((np.arange(n) / (n - 1) * k + f) * 2 * math.pi)
C_ = lambda n, k=1, f=0.: np.cos((np.arange(n) / (n - 1) * k + f) * 2 * math.pi)
R3 = lambda yaw, egim=0, yan=0: qmul(qeks((0, 1, 0), -np.radians(yaw)), qmul(qeks((1, 0, 0), -np.radians(egim)), qeks((0, 0, 1), -np.radians(yan))))

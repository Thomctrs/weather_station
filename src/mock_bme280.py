import random
from collections import namedtuple

Reading = namedtuple("Reading", ["temperature", "humidity", "pressure"])

def sample(bus, address, params):
    return Reading(
        temperature=round(random.uniform(15, 25), 1),
        humidity=round(random.uniform(40, 70), 1),
        pressure=round(random.uniform(990, 1020), 1)
    )

def load_calibration_params(bus, address):
    return None

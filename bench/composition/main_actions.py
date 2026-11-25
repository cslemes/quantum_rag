"""Independent NumPy actions; no circuit construction or Qiskit imports."""

import math

import numpy as np

from bench.composition.main_requests import load_contracts


def identify(row):
    by_schema = {c["schema_id"]: c for c in load_contracts()}
    if row.get("schema_id") not in by_schema:
        raise ValueError("Unknown schema")
    c = by_schema[row["schema_id"]]
    n = row["n_qubits"]
    if type(n) is not int or not c["n_qubits_min"] <= n <= 8:
        raise ValueError("Width outside contract")
    kind = "statevector" if c["id"][0] == "S" else "subspace" if c["id"][0] == "A" else "unitary"
    valid = [0] if kind == "statevector" else list(range(2 ** (n - (kind == "subspace"))))
    if (
        type(n) is not int
        or not c["n_qubits_min"] <= n <= 8
        or row.get("skill_group") != c["skill_group"]
        or row.get("oracle_kind") != kind
        or row.get("valid_inputs") != valid
        or row.get("contract_id", c["id"]) != c["id"]
    ):
        raise ValueError("Contract metadata/domain mismatch")
    validate_parameters(c["id"], n, row["params"])
    return c["id"], n, row["params"]


def validate_parameters(cid, n, p):
    if not isinstance(p, dict):
        raise ValueError("Parameters must be a dictionary")
    for value in p.values():
        if type(value) is int:
            continue
        if not isinstance(value, list) or not all(type(x) is int for x in value):
            raise ValueError("Parameters must be exact integers or integer vectors")

    def require(condition, message):
        if not condition:
            raise ValueError(message)

    def rational(name, state=False, exchange=False):
        num, den = p[name + "_num"], p[name + "_den"]
        require(den > 0, "Nonpositive angle denominator")
        require(num % (2 * den) != 0, "Trivial angle")
        if state:
            require(num % den != 0, "Zero state amplitude")
        if exchange:
            require((2 * num) % den != 0, "Degenerate exchange")

    try:
        if cid == "S01":
            rational("theta", state=True)
            rational("phi")
        elif cid in ("S02", "S03", "S04"):
            count = n * (n - 1) // 2 if cid == "S03" else n
            require(
                len(p["weights"]) == count and all(x > 0 for x in p["weights"]), "Invalid weights"
            )
            require(len(p["phase_nums"]) == count and p["phase_den"] > 0, "Invalid phases")
            if cid == "S04":
                require(0 < p["a_num"] < p["a_den"], "Invalid vacuum amplitude")
        elif cid in ("S05", "S06"):
            den = p["theta_den"]
            require(den > 0 and len(p["theta_nums"]) == n, "Invalid local angles")
            require(all(x % den != 0 for x in p["theta_nums"]), "Zero product amplitude")
            if cid == "S05":
                require(
                    all((2 * x) % den != 0 for x in p["theta_nums"]),
                    "Uniform graph preparation forbidden",
                )
            else:
                require(p["phi_den"] > 0 and len(p["phi_nums"]) == n, "Invalid local phases")
                require(
                    all(x % (2 * p["phi_den"]) != 0 for x in p["phi_nums"]), "Trivial local phase"
                )
        elif cid[0] == "R":
            size = 1 << n
            if cid != "R04":
                require(0 < p["mask"] < size, "Mask must be nonzero and in range")
            if cid == "R01":
                require(0 < p["shift"] < n, "Invalid shift")
            elif cid == "R02":
                rows = p["lower_rows"]
                require(
                    len(rows) == n
                    and all((1 << j) <= v < (1 << (j + 1)) for j, v in enumerate(rows)),
                    "Invalid triangular matrix",
                )
                require(any(v != 1 << j for j, v in enumerate(rows)), "Identity mixing forbidden")
            elif cid == "R03":
                require(0 < p["add"] < size, "Invalid addition")
            elif cid == "R04":
                require(
                    0 < p["add"] < (1 << (n - 1)) and 0 < p["shift"] < n - 1,
                    "Invalid controlled addition",
                )
            elif cid == "R05":
                require(1 <= p["split"] <= n - 2, "Invalid register split")
                require(
                    0 < p["multiplier"] < (1 << (n - p["split"])) and p["multiplier"] % 2 == 1,
                    "Invalid scale",
                )
            elif cid == "R06":
                require(
                    1 < p["multiplier"] < size and p["multiplier"] % 2 == 1, "Invalid multiplier"
                )
        else:
            rational("theta", exchange=cid == "A06")
            if cid.startswith("U") and cid != "U06":
                rational("phi")
            if cid == "A04":
                require(1 <= p["threshold"] < n - 2, "Invalid exact weight")
            if cid == "A05":
                require(2 <= p["threshold"] < n - 2, "Invalid threshold")
            if cid == "A06":
                require(0 <= p["pattern"] < (1 << (n - 3)), "Invalid pattern")
    except KeyError as exc:
        raise ValueError(f"Missing contract parameter: {exc.args[0]}") from exc


def angle(p, name):
    num, den = p[name + "_num"], p[name + "_den"]
    if type(num) is not int or type(den) is not int or den <= 0:
        raise ValueError("Invalid rational angle")
    return math.pi * num / den


def _rotation(axis, a):
    c, s = math.cos(a / 2), math.sin(a / 2)
    if axis == "X":
        return np.array([[c, -1j * s], [-1j * s, c]])
    if axis == "Y":
        return np.array([[c, -s], [s, c]], dtype=complex)
    return np.diag([np.exp(-1j * a / 2), np.exp(1j * a / 2)])


def _one(a, target, gate, condition=lambda x: True):
    out = a.copy()
    for x in range(len(a)):
        if not x & (1 << target) and condition(x):
            y = x | (1 << target)
            out[x] = gate[0, 0] * a[x] + gate[0, 1] * a[y]
            out[y] = gate[1, 0] * a[x] + gate[1, 1] * a[y]
    return out


def _swap(a, low, high, condition):
    out = a.copy()
    for x in range(len(a)):
        if condition(x):
            y = x ^ ((1 << low) | (1 << high)) if ((x >> low) ^ (x >> high)) & 1 else x
            out[y] = a[x]
    return out


def expected_main_action(row):
    cid, n, p = identify(row)
    size = 2**n
    inputs = row["valid_inputs"]
    if cid[0] == "S":
        state = np.zeros(size, dtype=complex)
        if cid == "S01":
            t, f = angle(p, "theta"), angle(p, "phi")
            state[0] = math.cos(t / 2) * np.exp(-1j * f / 2)
            state[-1] = math.sin(t / 2) * np.exp(1j * f / 2)
        elif cid in ("S02", "S03", "S04"):
            support = (
                [(1 << j) | (1 << k) for j in range(n) for k in range(j + 1, n)]
                if cid == "S03"
                else [1 << j for j in range(n)]
            )
            weights = np.asarray(p["weights"], dtype=float)
            if (
                len(weights) != len(support)
                or len(p["phase_nums"]) != len(support)
                or np.any(weights <= 0)
                or p["phase_den"] <= 0
            ):
                raise ValueError("Invalid state weights/phases")
            values = (
                weights
                / np.linalg.norm(weights)
                * np.exp(1j * np.pi * np.asarray(p["phase_nums"]) / p["phase_den"])
            )
            if cid == "S04":
                vacuum = p["a_num"] / p["a_den"]
                if not 0 < vacuum < 1:
                    raise ValueError("Invalid vacuum weight")
                state[0] = vacuum
                values *= math.sqrt(1 - vacuum**2)
            state[support] = values
        else:
            if len(p["theta_nums"]) != n or p["theta_den"] <= 0:
                raise ValueError("Invalid local angles")
            if cid == "S06" and (len(p["phi_nums"]) != n or p["phi_den"] <= 0):
                raise ValueError("Invalid local phases")
            for x in range(size):
                value = 1 + 0j
                for j, num in enumerate(p["theta_nums"]):
                    t = math.pi * num / p["theta_den"]
                    bit = (x >> j) & 1
                    value *= math.sin(t / 2) if bit else math.cos(t / 2)
                    if cid == "S06":
                        value *= np.exp(
                            1j * math.pi * p["phi_nums"][j] / p["phi_den"] * (bit - 0.5)
                        )
                if (
                    cid == "S05"
                    and sum(((x >> j) & 1) * ((x >> (j + 1)) & 1) for j in range(n - 1)) % 2
                ):
                    value = -value
                state[x] = value
        return state[:, None]
    if cid[0] == "R":
        destinations = []
        for x in inputs:
            if cid == "R01":
                if not 0 < p["mask"] < size or not 0 < p["shift"] < n:
                    raise ValueError("Invalid mask/shift")
                z = x ^ p["mask"]
                s = p["shift"]
                y = ((z << s) | (z >> (n - s))) & (size - 1)
            elif cid == "R02":
                rows = p["lower_rows"]
                if len(rows) != n or any(
                    not (1 << j) <= v < (1 << (j + 1)) for j, v in enumerate(rows)
                ):
                    raise ValueError("Invalid triangular rows")
                y = sum(((x & v).bit_count() % 2) << j for j, v in enumerate(rows)) ^ p["mask"]
            elif cid == "R03":
                y = ((x + p["add"]) % size) ^ p["mask"]
            elif cid == "R04":
                width = n - 1
                limit = 2**width
                s = p["shift"]
                if not 0 < s < width:
                    raise ValueError("Invalid data shift")
                z = ((x >> 1) + (x & 1) * p["add"]) % limit
                y = ((((z << s) | (z >> (width - s))) & (limit - 1)) << 1) | (x & 1)
            elif cid == "R05":
                split = p["split"]
                if (
                    not 1 <= split <= n - 2
                    or not 0 < p["multiplier"] < 2 ** (n - split)
                    or not p["multiplier"] % 2
                ):
                    raise ValueError("Invalid register parameters")
                low = x % (1 << split)
                high = x >> split
                y = ((((high + p["multiplier"] * low) % (1 << (n - split))) << split) | low) ^ p[
                    "mask"
                ]
            else:
                if not 1 < p["multiplier"] < size or not p["multiplier"] % 2:
                    raise ValueError("Invalid multiplier")
                y = ((x * p["multiplier"]) % size) ^ p["mask"]
            destinations.append(y)
        if set(destinations) != set(range(size)):
            raise ValueError("Map is not a permutation")
        out = np.zeros((size, size), dtype=complex)
        out[destinations, np.arange(size)] = 1
        return out
    a = np.eye(size, dtype=complex)[:, inputs]
    theta = angle(p, "theta")
    if cid[0] == "U":
        phi = angle(p, "phi") if cid != "U06" else 0
        if cid == "U01":
            a = _one(a, n - 1, _rotation("Y", theta), lambda x: bool(x & 1))
            return _one(a, 1, _rotation("Z", phi))
        if cid == "U02":
            a = _one(a, n - 1, _rotation("X", theta), lambda x: bool(x & 1))
            return _one(a, n - 1, _rotation("Z", phi))
        if cid == "U03":
            a = _one(a, n - 1, _rotation("Y", theta), lambda x: x & 3 == 2)
            return _one(a, 2, _rotation("X", phi))
        if cid == "U04":
            a = _one(a, n - 1, _rotation("Z", theta), lambda x: bool(x & 1))
            return _one(a, n - 1, _rotation("X", phi))
        if cid == "U05":
            a = _one(a, n - 1, _rotation("X", theta), lambda x: bool(x & 1))
            return _one(a, n - 1, _rotation("Y", phi), lambda x: bool(x & 2))
        a = _swap(a, n - 2, n - 1, lambda x: bool(x & 1))
        return _one(a, n - 1, _rotation("Y", theta))
    m = n - 2
    if cid == "A01":
        return _one(a, 2, _rotation("X", theta), lambda x: bool((x & 1) ^ ((x >> 1) & 1)))
    if cid == "A02":

        def pred(x):
            return x % (1 << m) == (1 << m) - 1
    elif cid == "A03":

        def pred(x):
            return x % (1 << m) != 0
    elif cid == "A04":
        if not 1 <= p["threshold"] < m:
            raise ValueError("Invalid exact weight")

        def pred(x):
            return (x % (1 << m)).bit_count() == p["threshold"]
    elif cid == "A05":
        if not 2 <= p["threshold"] < m:
            raise ValueError("Invalid threshold")

        def pred(x):
            return (x % (1 << m)).bit_count() >= p["threshold"]
    else:
        low, high = n - 3, n - 2
        if not 0 <= p["pattern"] < 1 << low:
            raise ValueError("Invalid exchange pattern")
        out = a.copy()
        c, s = math.cos(theta), math.sin(theta)
        for x in range(size):
            if x % (1 << low) == p["pattern"] and x & (1 << low) and not x & (1 << high):
                y = x ^ ((1 << low) | (1 << high))
                out[x] = c * a[x] - s * a[y]
                out[y] = s * a[x] + c * a[y]
        return out
    axis = "Y" if cid in ("A02", "A04") else "Z" if cid == "A05" else "X"
    return _one(a, n - 2, _rotation(axis, theta), pred)

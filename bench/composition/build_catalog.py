"""Deterministic specification catalog. References are built and verified separately."""

import hashlib
import json
from pathlib import Path

import yaml

from bench.composition.schema import Catalog

ROOT = Path(__file__).resolve().parent


def build_catalog():
    tasks, partitions, parameters = [], {}, {}

    def add(split, group, family, schema, n, description, params, kind="unitary", inputs=None):
        key = f"{split}_{group}"
        ids = partitions.setdefault(key, [])
        tid = f"{key.lower()}_{len(ids) + 1:02d}"
        ids.append(tid)
        statement = (
            f"Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente {n} qubits, "
            "sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o "
            "bit menos significativo. "
            + description
            + " Aceita-se uma fase global comum a todas as entradas válidas."
        )
        tasks.append(
            dict(
                public=dict(id=tid, statement=statement, n_qubits=n),
                group=group,
                family=family,
                schema_id=schema,
                oracle_kind=kind,
                reference_path=f"references/{tid}.qpy",
                valid_inputs=inputs if inputs is not None else list(range(2**n)),
            )
        )
        parameters[tid] = params

    for split, count, offset in [("test", 20, 0), ("dev", 10, 5)]:
        for i in range(count):
            family = i % 4
            v = i // 4 + offset
            n = 3 + v % 6
            if split == "dev":
                n = 7 + v % 2 if family == 3 else 8
            if family == 0:
                edges = [(j, j + 1) for j in range(n - 1)]
                marked = v % n
                add(
                    split,
                    "A",
                    "graph_state",
                    "graph_preparation",
                    n,
                    f"A partir de |0...0>, prepare o estado com amplitude "
                    f"2**(-{n}/2)*(-1)**(x_{marked}+"
                    + "+".join(f"x_{a}*x_{b}" for a, b in edges)
                    + ") em cada |x>.",
                    dict(edges=edges, marked=marked),
                    "statevector",
                    [0],
                )
            elif family == 1:
                shift = 1 + v % (n - 1)
                mask = 1 + v
                add(
                    split,
                    "A",
                    "qubit_permutation",
                    "rotate_xor",
                    n,
                    f"Para toda entrada |x>, produza |y>, onde y_j=x_((j+{shift}) mod {n}) XOR m_j "
                    f"e m é o inteiro {mask}.",
                    dict(shift=shift, mask=mask),
                )
            elif family == 2:
                angle = f"{2 * v + 1}*pi/17"
                add(
                    split,
                    "A",
                    "diagonal_phase_ising",
                    "local_pair_phase",
                    n,
                    f"Para toda entrada |x>, aplique exp(i*({angle})*(z_0+2*z_1*z_{n - 1})), "
                    "onde z_j=(-1)**x_j, preservando os bits.",
                    dict(angle_numerator=2 * v + 1, angle_denominator=17),
                )
            else:
                add(
                    split,
                    "A",
                    "qft",
                    "inverse_fourier" if split == "test" else "forward_fourier",
                    n,
                    f"Implemente |x> -> 2**(-{n}/2)*sum_y "
                    f"exp({-2 if split == 'test' else 2}*pi*i*x*y/2**{n})|y>. "
                    "A ordem dos bits da saída é a mesma ordem numérica da entrada, sem "
                    "reversão implícita.",
                    dict(inverse=split == "test"),
                )
    for split, count in [("test", 20), ("dev", 10)]:
        for i in range(count):
            k, v = i % 5, i // 5
            n = 4 + v if split == "test" else 5 + v
            angle = f"{2 * v + 1}*pi/11"
            if split == "test":
                schemas = [
                    "prepare_control",
                    "predicate_phase_uncompute",
                    "permute_transform_unpermute",
                    "entangle_phase_disentangle",
                    "two_registers_interaction",
                ]
                if k == 0:
                    desc = (
                        f"A partir de zero, prepare q0 em (|0>+|1>)/sqrt(2) e q1 em "
                        f"cos({angle}/2)|0>+sin({angle}/2)|1>. Depois aplique X em q{n - 1} "
                        "se e somente se q0=q1=1; os demais qubits ficam em zero."
                    )
                    kind, inputs = "statevector", [0]
                elif k == 1:
                    desc = (
                        f"q{n - 1} é ancilla inicialmente zero. Para toda entrada dos "
                        f"outros qubits, "
                        f"aplique a fase exp(i*({angle})*(x0 XOR (x1 AND x2))), preserve "
                        f"os dados e "
                        f"restaure q{n - 1} em zero. A ação fora desse subespaço não é "
                        f"especificada."
                    )
                    kind, inputs = "subspace", list(range(2 ** (n - 1)))
                elif k == 2:
                    desc = (
                        f"Para toda entrada, faça a composição P inversa depois de V depois de P. "
                        f"P move o bit de qj para q((j+1) mod {n}); V aplica RY({angle}) em q0 "
                        "e depois CX com controle q0 e alvo q2. RY(theta)=exp(-i*theta*Y/2)."
                    )
                    kind, inputs = "unitary", None
                elif k == 3:
                    desc = (
                        f"Para toda entrada, implemente E inversa depois de D depois de E. "
                        f"E aplica H em q0 e depois CX de q0 para cada q1 até q{n - 1}; "
                        f"D aplica exp(i*({angle})*z_{n - 1}), com z_j=(-1)**x_j."
                    )
                    kind, inputs = "unitary", None
                else:
                    desc = (
                        f"A partir de zero, prepare Bell (|00>+|11>)/sqrt(2) em (q0,q1), "
                        f"e cos({angle}/2)|0>+sin({angle}/2)|1> em q2; demais qubits zero. "
                        f"Depois aplique exp(i*({angle})*x1*x2) e CX de q2 para q{n - 1}."
                    )
                    kind, inputs = "statevector", [0]
            else:
                schemas = [
                    "phase_then_graph",
                    "control_then_fourier",
                    "register_product",
                    "phase_then_rotate",
                    "parity_into_output",
                ]
                if k == 0:
                    desc = (
                        f"A partir de zero, prepare todos os qubits em |+>, aplique fase "
                        f"exp(i*({angle})*x0), "
                        f"e depois CZ entre q0 e cada q1 até q{n - 1}."
                    )
                    kind, inputs = "statevector", [0]
                elif k == 1:
                    desc = (
                        f"Para toda entrada, primeiro CX de q{n - 1} para q0; depois "
                        f"Fourier direta "
                        f"nos qubits q0..q{n - 2}: |a> -> sum_b "
                        f"exp(2*pi*i*a*b/2**{n - 1})|b>/sqrt(2**{n - 1}). "
                        f"q{n - 1} não participa da Fourier."
                    )
                    kind, inputs = "unitary", None
                elif k == 2:
                    desc = (
                        f"A partir de zero, prepare GHZ em q0,q1,q2 com fase relativa "
                        f"exp(i*({angle})); "
                        f"prepare q3 em |1> e os qubits q4..q{n - 1} em |+>. Os "
                        f"registradores ficam em produto."
                    )
                    kind, inputs = "statevector", [0]
                elif k == 3:
                    desc = (
                        f"Para toda entrada, aplique exp(i*({angle})*x0*x2) e depois mova cada bit "
                        f"de qj para q((j+2) mod {n})."
                    )
                    kind, inputs = "unitary", None
                else:
                    desc = (
                        f"Para toda entrada |x>, preserve q0..q{n - 2} e substitua "
                        f"x_{n - 1} por x_{n - 1} XOR x0 XOR x1 XOR x2. Depois aplique Z "
                        f"em q{n - 1}."
                    )
                    kind, inputs = "unitary", None
            add(
                split,
                "B",
                "composition",
                schemas[k],
                n,
                desc,
                dict(variant=v, angle_numerator=2 * v + 1, angle_denominator=11),
                kind,
                inputs,
            )
    for i in range(10):
        n = 3 + i % 5
        marked = (1 + 2 * i) % (2**n)
        rounds = 1 + i // 5
        add(
            "test",
            "C",
            "amplitude_amplification",
            "grover_explicit",
            n,
            f"A partir de zero, prepare |s>, superposição uniforme dos {2**n} estados. "
            f"Aplique {rounds} iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de "
            f"|{marked}>. A ordem é O primeiro e reflexão depois em cada iteração. "
            f"Entregue o estado final coerente.",
            dict(marked=marked, rounds=rounds),
            "statevector",
            [0],
        )
        n = 4 + i % 5
        m = n - 1
        value = 1 + 2 * (i // 5)
        add(
            "test",
            "C",
            "phase_estimation",
            "qpe_exact_phase",
            n,
            f"q0..q{m - 1} formam a estimativa; q{m} é o alvo. Implemente a transformação "
            f"unitária de estimação de fase de U=diag(1,exp(2*pi*i*{value}/{2**m})): "
            f"H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, "
            f"depois Fourier inversa no registrador de estimativa, sem reversão de bits. "
            "Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda "
            "entrada do registrador completo, inclusive superposições, até fase global comum. "
            "São aceitas decomposições equivalentes à transformação inteira.",
            dict(phase_numerator=value, precision=m),
            "unitary",
            list(range(2**n)),
        )

    for i in range(5):
        n = 3 + i
        angle = f"{2 * i + 1}*pi/13"
        add(
            "dev",
            "C",
            "hadamard_test",
            "real_overlap_test",
            n,
            f"q0 é controle. A partir de zero, prepare q1 em cos({angle}/2)|0>+sin({angle}/2)|1>. "
            "Faça o teste de Hadamard real de Z sobre q1: H no controle, Z controlado "
            "pelo controle, "
            "H no controle. Preserve o estado conjunto coerente, demais qubits zero.",
            dict(angle_numerator=2 * i + 1, angle_denominator=13),
            "statevector",
            [0],
        )
        add(
            "dev",
            "C",
            "swap_test",
            "single_qubit_overlap",
            n,
            f"q0 é controle, q1 e q2 são os estados comparados. A partir de zero, prepare "
            f"q1 em |+> e q2 em cos({angle}/2)|0>+sin({angle}/2)|1>. "
            "Faça H em q0, troca de q1 e q2 condicionada a q0=1 e H em q0. "
            "Preserve o estado conjunto coerente; qubits restantes zero.",
            dict(angle_numerator=2 * i + 1, angle_denominator=13),
            "statevector",
            [0],
        )
    return Catalog.model_validate(dict(tasks=tasks, partitions=partitions)), parameters


def main():
    catalog, parameters = build_catalog()
    raw = yaml.safe_dump(catalog.model_dump(), allow_unicode=True, sort_keys=False)
    (ROOT / "catalog.yaml").write_text(raw, encoding="utf-8")
    (ROOT / "parameters.json").write_text(
        json.dumps(parameters, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Catálogo concreto de composição",
        "",
        "Estado: enunciados definidos; consulte verification.json para as referências. Não "
        "congelado para avaliação.",
        "",
        "As tarefas A são controles de habilidades conhecidas; B mede composição; C mede "
        "famílias reservadas.",
        "QPE verifica a transformação unitária inteira, incluindo superposições; não exige "
        "uma sequência específica de portas.",
        "Referências: references/*.qpy. Verificador: bench.composition.verify.",
        "",
    ]
    by_id = {t.public.id: t for t in catalog.tasks}
    for part, ids in catalog.partitions.items():
        lines += [f"## {part} ({len(ids)} tarefas)", ""]
        for tid in ids:
            t = by_id[tid]
            lines += [
                f"### {tid} — {t.family}, {t.public.n_qubits} qubits",
                "",
                t.public.statement,
                "",
                f"Critério: {t.oracle_kind}; esquema: `{t.schema_id}`; entradas válidas: "
                + (
                    "somente |0...0>."
                    if t.valid_inputs == [0]
                    else f"{len(t.valid_inputs)} estados da base."
                ),
                "",
            ]
    (ROOT / "CATALOG.md").write_text("\n".join(lines), encoding="utf-8")
    print(
        json.dumps(
            dict(
                tasks=len(catalog.tasks),
                counts={k: len(v) for k, v in catalog.partitions.items()},
                sha256=hashlib.sha256(raw.encode()).hexdigest(),
            )
        )
    )


if __name__ == "__main__":
    main()

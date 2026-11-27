# Catálogo concreto de composição

Estado: enunciados definidos; consulte verification.json para as referências. Não congelado para avaliação.

As tarefas A são controles de habilidades conhecidas; B mede composição; C mede famílias reservadas.
QPE verifica a transformação unitária inteira, incluindo superposições; não exige uma sequência específica de portas.
Referências: references/*.qpy. Verificador: bench.composition.verify.

## test_A (20 tarefas)

### test_a_01 — graph_state, 3 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 3 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de |0...0>, prepare o estado com amplitude 2**(-3/2)*(-1)**(x_0+x_0*x_1+x_1*x_2) em cada |x>. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `graph_preparation`; entradas válidas: somente |0...0>.

### test_a_02 — qubit_permutation, 3 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 3 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, produza |y>, onde y_j=x_((j+1) mod 3) XOR m_j e m é o inteiro 1. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `rotate_xor`; entradas válidas: 8 estados da base.

### test_a_03 — diagonal_phase_ising, 3 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 3 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, aplique exp(i*(1*pi/17)*(z_0+2*z_1*z_2)), onde z_j=(-1)**x_j, preservando os bits. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `local_pair_phase`; entradas válidas: 8 estados da base.

### test_a_04 — qft, 3 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 3 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Implemente |x> -> 2**(-3/2)*sum_y exp(-2*pi*i*x*y/2**3)|y>. A ordem dos bits da saída é a mesma ordem numérica da entrada, sem reversão implícita. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `inverse_fourier`; entradas válidas: 8 estados da base.

### test_a_05 — graph_state, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de |0...0>, prepare o estado com amplitude 2**(-4/2)*(-1)**(x_1+x_0*x_1+x_1*x_2+x_2*x_3) em cada |x>. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `graph_preparation`; entradas válidas: somente |0...0>.

### test_a_06 — qubit_permutation, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, produza |y>, onde y_j=x_((j+2) mod 4) XOR m_j e m é o inteiro 2. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `rotate_xor`; entradas válidas: 16 estados da base.

### test_a_07 — diagonal_phase_ising, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, aplique exp(i*(3*pi/17)*(z_0+2*z_1*z_3)), onde z_j=(-1)**x_j, preservando os bits. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `local_pair_phase`; entradas válidas: 16 estados da base.

### test_a_08 — qft, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Implemente |x> -> 2**(-4/2)*sum_y exp(-2*pi*i*x*y/2**4)|y>. A ordem dos bits da saída é a mesma ordem numérica da entrada, sem reversão implícita. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `inverse_fourier`; entradas válidas: 16 estados da base.

### test_a_09 — graph_state, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de |0...0>, prepare o estado com amplitude 2**(-5/2)*(-1)**(x_2+x_0*x_1+x_1*x_2+x_2*x_3+x_3*x_4) em cada |x>. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `graph_preparation`; entradas válidas: somente |0...0>.

### test_a_10 — qubit_permutation, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, produza |y>, onde y_j=x_((j+3) mod 5) XOR m_j e m é o inteiro 3. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `rotate_xor`; entradas válidas: 32 estados da base.

### test_a_11 — diagonal_phase_ising, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, aplique exp(i*(5*pi/17)*(z_0+2*z_1*z_4)), onde z_j=(-1)**x_j, preservando os bits. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `local_pair_phase`; entradas válidas: 32 estados da base.

### test_a_12 — qft, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Implemente |x> -> 2**(-5/2)*sum_y exp(-2*pi*i*x*y/2**5)|y>. A ordem dos bits da saída é a mesma ordem numérica da entrada, sem reversão implícita. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `inverse_fourier`; entradas válidas: 32 estados da base.

### test_a_13 — graph_state, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de |0...0>, prepare o estado com amplitude 2**(-6/2)*(-1)**(x_3+x_0*x_1+x_1*x_2+x_2*x_3+x_3*x_4+x_4*x_5) em cada |x>. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `graph_preparation`; entradas válidas: somente |0...0>.

### test_a_14 — qubit_permutation, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, produza |y>, onde y_j=x_((j+4) mod 6) XOR m_j e m é o inteiro 4. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `rotate_xor`; entradas válidas: 64 estados da base.

### test_a_15 — diagonal_phase_ising, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, aplique exp(i*(7*pi/17)*(z_0+2*z_1*z_5)), onde z_j=(-1)**x_j, preservando os bits. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `local_pair_phase`; entradas válidas: 64 estados da base.

### test_a_16 — qft, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Implemente |x> -> 2**(-6/2)*sum_y exp(-2*pi*i*x*y/2**6)|y>. A ordem dos bits da saída é a mesma ordem numérica da entrada, sem reversão implícita. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `inverse_fourier`; entradas válidas: 64 estados da base.

### test_a_17 — graph_state, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de |0...0>, prepare o estado com amplitude 2**(-7/2)*(-1)**(x_4+x_0*x_1+x_1*x_2+x_2*x_3+x_3*x_4+x_4*x_5+x_5*x_6) em cada |x>. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `graph_preparation`; entradas válidas: somente |0...0>.

### test_a_18 — qubit_permutation, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, produza |y>, onde y_j=x_((j+5) mod 7) XOR m_j e m é o inteiro 5. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `rotate_xor`; entradas válidas: 128 estados da base.

### test_a_19 — diagonal_phase_ising, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, aplique exp(i*(9*pi/17)*(z_0+2*z_1*z_6)), onde z_j=(-1)**x_j, preservando os bits. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `local_pair_phase`; entradas válidas: 128 estados da base.

### test_a_20 — qft, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Implemente |x> -> 2**(-7/2)*sum_y exp(-2*pi*i*x*y/2**7)|y>. A ordem dos bits da saída é a mesma ordem numérica da entrada, sem reversão implícita. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `inverse_fourier`; entradas válidas: 128 estados da base.

## dev_A (10 tarefas)

### dev_a_01 — graph_state, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de |0...0>, prepare o estado com amplitude 2**(-8/2)*(-1)**(x_5+x_0*x_1+x_1*x_2+x_2*x_3+x_3*x_4+x_4*x_5+x_5*x_6+x_6*x_7) em cada |x>. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `graph_preparation`; entradas válidas: somente |0...0>.

### dev_a_02 — qubit_permutation, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, produza |y>, onde y_j=x_((j+6) mod 8) XOR m_j e m é o inteiro 6. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `rotate_xor`; entradas válidas: 256 estados da base.

### dev_a_03 — diagonal_phase_ising, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, aplique exp(i*(11*pi/17)*(z_0+2*z_1*z_7)), onde z_j=(-1)**x_j, preservando os bits. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `local_pair_phase`; entradas válidas: 256 estados da base.

### dev_a_04 — qft, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Implemente |x> -> 2**(-8/2)*sum_y exp(2*pi*i*x*y/2**8)|y>. A ordem dos bits da saída é a mesma ordem numérica da entrada, sem reversão implícita. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `forward_fourier`; entradas válidas: 256 estados da base.

### dev_a_05 — graph_state, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de |0...0>, prepare o estado com amplitude 2**(-8/2)*(-1)**(x_6+x_0*x_1+x_1*x_2+x_2*x_3+x_3*x_4+x_4*x_5+x_5*x_6+x_6*x_7) em cada |x>. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `graph_preparation`; entradas válidas: somente |0...0>.

### dev_a_06 — qubit_permutation, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, produza |y>, onde y_j=x_((j+7) mod 8) XOR m_j e m é o inteiro 7. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `rotate_xor`; entradas válidas: 256 estados da base.

### dev_a_07 — diagonal_phase_ising, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, aplique exp(i*(13*pi/17)*(z_0+2*z_1*z_7)), onde z_j=(-1)**x_j, preservando os bits. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `local_pair_phase`; entradas válidas: 256 estados da base.

### dev_a_08 — qft, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Implemente |x> -> 2**(-7/2)*sum_y exp(2*pi*i*x*y/2**7)|y>. A ordem dos bits da saída é a mesma ordem numérica da entrada, sem reversão implícita. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `forward_fourier`; entradas válidas: 128 estados da base.

### dev_a_09 — graph_state, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de |0...0>, prepare o estado com amplitude 2**(-8/2)*(-1)**(x_7+x_0*x_1+x_1*x_2+x_2*x_3+x_3*x_4+x_4*x_5+x_5*x_6+x_6*x_7) em cada |x>. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `graph_preparation`; entradas válidas: somente |0...0>.

### dev_a_10 — qubit_permutation, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, produza |y>, onde y_j=x_((j+1) mod 8) XOR m_j e m é o inteiro 8. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `rotate_xor`; entradas válidas: 256 estados da base.

## test_B (20 tarefas)

### test_b_01 — composition, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare q0 em (|0>+|1>)/sqrt(2) e q1 em cos(1*pi/11/2)|0>+sin(1*pi/11/2)|1>. Depois aplique X em q3 se e somente se q0=q1=1; os demais qubits ficam em zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `prepare_control`; entradas válidas: somente |0...0>.

### test_b_02 — composition, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q3 é ancilla inicialmente zero. Para toda entrada dos outros qubits, aplique a fase exp(i*(1*pi/11)*(x0 XOR (x1 AND x2))), preserve os dados e restaure q3 em zero. A ação fora desse subespaço não é especificada. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: subspace; esquema: `predicate_phase_uncompute`; entradas válidas: 8 estados da base.

### test_b_03 — composition, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, faça a composição P inversa depois de V depois de P. P move o bit de qj para q((j+1) mod 4); V aplica RY(1*pi/11) em q0 e depois CX com controle q0 e alvo q2. RY(theta)=exp(-i*theta*Y/2). Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `permute_transform_unpermute`; entradas válidas: 16 estados da base.

### test_b_04 — composition, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, implemente E inversa depois de D depois de E. E aplica H em q0 e depois CX de q0 para cada q1 até q3; D aplica exp(i*(1*pi/11)*z_3), com z_j=(-1)**x_j. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `entangle_phase_disentangle`; entradas válidas: 16 estados da base.

### test_b_05 — composition, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare Bell (|00>+|11>)/sqrt(2) em (q0,q1), e cos(1*pi/11/2)|0>+sin(1*pi/11/2)|1> em q2; demais qubits zero. Depois aplique exp(i*(1*pi/11)*x1*x2) e CX de q2 para q3. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `two_registers_interaction`; entradas válidas: somente |0...0>.

### test_b_06 — composition, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare q0 em (|0>+|1>)/sqrt(2) e q1 em cos(3*pi/11/2)|0>+sin(3*pi/11/2)|1>. Depois aplique X em q4 se e somente se q0=q1=1; os demais qubits ficam em zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `prepare_control`; entradas válidas: somente |0...0>.

### test_b_07 — composition, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q4 é ancilla inicialmente zero. Para toda entrada dos outros qubits, aplique a fase exp(i*(3*pi/11)*(x0 XOR (x1 AND x2))), preserve os dados e restaure q4 em zero. A ação fora desse subespaço não é especificada. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: subspace; esquema: `predicate_phase_uncompute`; entradas válidas: 16 estados da base.

### test_b_08 — composition, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, faça a composição P inversa depois de V depois de P. P move o bit de qj para q((j+1) mod 5); V aplica RY(3*pi/11) em q0 e depois CX com controle q0 e alvo q2. RY(theta)=exp(-i*theta*Y/2). Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `permute_transform_unpermute`; entradas válidas: 32 estados da base.

### test_b_09 — composition, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, implemente E inversa depois de D depois de E. E aplica H em q0 e depois CX de q0 para cada q1 até q4; D aplica exp(i*(3*pi/11)*z_4), com z_j=(-1)**x_j. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `entangle_phase_disentangle`; entradas válidas: 32 estados da base.

### test_b_10 — composition, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare Bell (|00>+|11>)/sqrt(2) em (q0,q1), e cos(3*pi/11/2)|0>+sin(3*pi/11/2)|1> em q2; demais qubits zero. Depois aplique exp(i*(3*pi/11)*x1*x2) e CX de q2 para q4. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `two_registers_interaction`; entradas válidas: somente |0...0>.

### test_b_11 — composition, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare q0 em (|0>+|1>)/sqrt(2) e q1 em cos(5*pi/11/2)|0>+sin(5*pi/11/2)|1>. Depois aplique X em q5 se e somente se q0=q1=1; os demais qubits ficam em zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `prepare_control`; entradas válidas: somente |0...0>.

### test_b_12 — composition, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q5 é ancilla inicialmente zero. Para toda entrada dos outros qubits, aplique a fase exp(i*(5*pi/11)*(x0 XOR (x1 AND x2))), preserve os dados e restaure q5 em zero. A ação fora desse subespaço não é especificada. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: subspace; esquema: `predicate_phase_uncompute`; entradas válidas: 32 estados da base.

### test_b_13 — composition, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, faça a composição P inversa depois de V depois de P. P move o bit de qj para q((j+1) mod 6); V aplica RY(5*pi/11) em q0 e depois CX com controle q0 e alvo q2. RY(theta)=exp(-i*theta*Y/2). Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `permute_transform_unpermute`; entradas válidas: 64 estados da base.

### test_b_14 — composition, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, implemente E inversa depois de D depois de E. E aplica H em q0 e depois CX de q0 para cada q1 até q5; D aplica exp(i*(5*pi/11)*z_5), com z_j=(-1)**x_j. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `entangle_phase_disentangle`; entradas válidas: 64 estados da base.

### test_b_15 — composition, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare Bell (|00>+|11>)/sqrt(2) em (q0,q1), e cos(5*pi/11/2)|0>+sin(5*pi/11/2)|1> em q2; demais qubits zero. Depois aplique exp(i*(5*pi/11)*x1*x2) e CX de q2 para q5. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `two_registers_interaction`; entradas válidas: somente |0...0>.

### test_b_16 — composition, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare q0 em (|0>+|1>)/sqrt(2) e q1 em cos(7*pi/11/2)|0>+sin(7*pi/11/2)|1>. Depois aplique X em q6 se e somente se q0=q1=1; os demais qubits ficam em zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `prepare_control`; entradas válidas: somente |0...0>.

### test_b_17 — composition, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q6 é ancilla inicialmente zero. Para toda entrada dos outros qubits, aplique a fase exp(i*(7*pi/11)*(x0 XOR (x1 AND x2))), preserve os dados e restaure q6 em zero. A ação fora desse subespaço não é especificada. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: subspace; esquema: `predicate_phase_uncompute`; entradas válidas: 64 estados da base.

### test_b_18 — composition, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, faça a composição P inversa depois de V depois de P. P move o bit de qj para q((j+1) mod 7); V aplica RY(7*pi/11) em q0 e depois CX com controle q0 e alvo q2. RY(theta)=exp(-i*theta*Y/2). Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `permute_transform_unpermute`; entradas válidas: 128 estados da base.

### test_b_19 — composition, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, implemente E inversa depois de D depois de E. E aplica H em q0 e depois CX de q0 para cada q1 até q6; D aplica exp(i*(7*pi/11)*z_6), com z_j=(-1)**x_j. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `entangle_phase_disentangle`; entradas válidas: 128 estados da base.

### test_b_20 — composition, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare Bell (|00>+|11>)/sqrt(2) em (q0,q1), e cos(7*pi/11/2)|0>+sin(7*pi/11/2)|1> em q2; demais qubits zero. Depois aplique exp(i*(7*pi/11)*x1*x2) e CX de q2 para q6. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `two_registers_interaction`; entradas válidas: somente |0...0>.

## dev_B (10 tarefas)

### dev_b_01 — composition, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare todos os qubits em |+>, aplique fase exp(i*(1*pi/11)*x0), e depois CZ entre q0 e cada q1 até q4. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `phase_then_graph`; entradas válidas: somente |0...0>.

### dev_b_02 — composition, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, primeiro CX de q4 para q0; depois Fourier direta nos qubits q0..q3: |a> -> sum_b exp(2*pi*i*a*b/2**4)|b>/sqrt(2**4). q4 não participa da Fourier. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `control_then_fourier`; entradas válidas: 32 estados da base.

### dev_b_03 — composition, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare GHZ em q0,q1,q2 com fase relativa exp(i*(1*pi/11)); prepare q3 em |1> e os qubits q4..q4 em |+>. Os registradores ficam em produto. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `register_product`; entradas válidas: somente |0...0>.

### dev_b_04 — composition, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, aplique exp(i*(1*pi/11)*x0*x2) e depois mova cada bit de qj para q((j+2) mod 5). Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `phase_then_rotate`; entradas válidas: 32 estados da base.

### dev_b_05 — composition, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, preserve q0..q3 e substitua x_4 por x_4 XOR x0 XOR x1 XOR x2. Depois aplique Z em q4. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `parity_into_output`; entradas válidas: 32 estados da base.

### dev_b_06 — composition, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare todos os qubits em |+>, aplique fase exp(i*(3*pi/11)*x0), e depois CZ entre q0 e cada q1 até q5. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `phase_then_graph`; entradas válidas: somente |0...0>.

### dev_b_07 — composition, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, primeiro CX de q5 para q0; depois Fourier direta nos qubits q0..q4: |a> -> sum_b exp(2*pi*i*a*b/2**5)|b>/sqrt(2**5). q5 não participa da Fourier. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `control_then_fourier`; entradas válidas: 64 estados da base.

### dev_b_08 — composition, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare GHZ em q0,q1,q2 com fase relativa exp(i*(3*pi/11)); prepare q3 em |1> e os qubits q4..q5 em |+>. Os registradores ficam em produto. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `register_product`; entradas válidas: somente |0...0>.

### dev_b_09 — composition, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada, aplique exp(i*(3*pi/11)*x0*x2) e depois mova cada bit de qj para q((j+2) mod 6). Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `phase_then_rotate`; entradas válidas: 64 estados da base.

### dev_b_10 — composition, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. Para toda entrada |x>, preserve q0..q4 e substitua x_5 por x_5 XOR x0 XOR x1 XOR x2. Depois aplique Z em q5. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `parity_into_output`; entradas válidas: 64 estados da base.

## test_C (20 tarefas)

### test_c_01 — amplitude_amplification, 3 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 3 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare |s>, superposição uniforme dos 8 estados. Aplique 1 iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de |1>. A ordem é O primeiro e reflexão depois em cada iteração. Entregue o estado final coerente. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `grover_explicit`; entradas válidas: somente |0...0>.

### test_c_02 — phase_estimation, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0..q2 formam a estimativa; q3 é o alvo. Implemente a transformação unitária de estimação de fase de U=diag(1,exp(2*pi*i*1/8)): H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, depois Fourier inversa no registrador de estimativa, sem reversão de bits. Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda entrada do registrador completo, inclusive superposições, até fase global comum. São aceitas decomposições equivalentes à transformação inteira. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `qpe_exact_phase`; entradas válidas: 16 estados da base.

### test_c_03 — amplitude_amplification, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare |s>, superposição uniforme dos 16 estados. Aplique 1 iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de |3>. A ordem é O primeiro e reflexão depois em cada iteração. Entregue o estado final coerente. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `grover_explicit`; entradas válidas: somente |0...0>.

### test_c_04 — phase_estimation, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0..q3 formam a estimativa; q4 é o alvo. Implemente a transformação unitária de estimação de fase de U=diag(1,exp(2*pi*i*1/16)): H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, depois Fourier inversa no registrador de estimativa, sem reversão de bits. Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda entrada do registrador completo, inclusive superposições, até fase global comum. São aceitas decomposições equivalentes à transformação inteira. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `qpe_exact_phase`; entradas válidas: 32 estados da base.

### test_c_05 — amplitude_amplification, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare |s>, superposição uniforme dos 32 estados. Aplique 1 iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de |5>. A ordem é O primeiro e reflexão depois em cada iteração. Entregue o estado final coerente. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `grover_explicit`; entradas válidas: somente |0...0>.

### test_c_06 — phase_estimation, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0..q4 formam a estimativa; q5 é o alvo. Implemente a transformação unitária de estimação de fase de U=diag(1,exp(2*pi*i*1/32)): H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, depois Fourier inversa no registrador de estimativa, sem reversão de bits. Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda entrada do registrador completo, inclusive superposições, até fase global comum. São aceitas decomposições equivalentes à transformação inteira. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `qpe_exact_phase`; entradas válidas: 64 estados da base.

### test_c_07 — amplitude_amplification, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare |s>, superposição uniforme dos 64 estados. Aplique 1 iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de |7>. A ordem é O primeiro e reflexão depois em cada iteração. Entregue o estado final coerente. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `grover_explicit`; entradas válidas: somente |0...0>.

### test_c_08 — phase_estimation, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0..q5 formam a estimativa; q6 é o alvo. Implemente a transformação unitária de estimação de fase de U=diag(1,exp(2*pi*i*1/64)): H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, depois Fourier inversa no registrador de estimativa, sem reversão de bits. Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda entrada do registrador completo, inclusive superposições, até fase global comum. São aceitas decomposições equivalentes à transformação inteira. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `qpe_exact_phase`; entradas válidas: 128 estados da base.

### test_c_09 — amplitude_amplification, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare |s>, superposição uniforme dos 128 estados. Aplique 1 iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de |9>. A ordem é O primeiro e reflexão depois em cada iteração. Entregue o estado final coerente. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `grover_explicit`; entradas válidas: somente |0...0>.

### test_c_10 — phase_estimation, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0..q6 formam a estimativa; q7 é o alvo. Implemente a transformação unitária de estimação de fase de U=diag(1,exp(2*pi*i*1/128)): H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, depois Fourier inversa no registrador de estimativa, sem reversão de bits. Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda entrada do registrador completo, inclusive superposições, até fase global comum. São aceitas decomposições equivalentes à transformação inteira. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `qpe_exact_phase`; entradas válidas: 256 estados da base.

### test_c_11 — amplitude_amplification, 3 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 3 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare |s>, superposição uniforme dos 8 estados. Aplique 2 iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de |3>. A ordem é O primeiro e reflexão depois em cada iteração. Entregue o estado final coerente. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `grover_explicit`; entradas válidas: somente |0...0>.

### test_c_12 — phase_estimation, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0..q2 formam a estimativa; q3 é o alvo. Implemente a transformação unitária de estimação de fase de U=diag(1,exp(2*pi*i*3/8)): H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, depois Fourier inversa no registrador de estimativa, sem reversão de bits. Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda entrada do registrador completo, inclusive superposições, até fase global comum. São aceitas decomposições equivalentes à transformação inteira. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `qpe_exact_phase`; entradas válidas: 16 estados da base.

### test_c_13 — amplitude_amplification, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare |s>, superposição uniforme dos 16 estados. Aplique 2 iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de |13>. A ordem é O primeiro e reflexão depois em cada iteração. Entregue o estado final coerente. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `grover_explicit`; entradas válidas: somente |0...0>.

### test_c_14 — phase_estimation, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0..q3 formam a estimativa; q4 é o alvo. Implemente a transformação unitária de estimação de fase de U=diag(1,exp(2*pi*i*3/16)): H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, depois Fourier inversa no registrador de estimativa, sem reversão de bits. Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda entrada do registrador completo, inclusive superposições, até fase global comum. São aceitas decomposições equivalentes à transformação inteira. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `qpe_exact_phase`; entradas válidas: 32 estados da base.

### test_c_15 — amplitude_amplification, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare |s>, superposição uniforme dos 32 estados. Aplique 2 iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de |15>. A ordem é O primeiro e reflexão depois em cada iteração. Entregue o estado final coerente. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `grover_explicit`; entradas válidas: somente |0...0>.

### test_c_16 — phase_estimation, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0..q4 formam a estimativa; q5 é o alvo. Implemente a transformação unitária de estimação de fase de U=diag(1,exp(2*pi*i*3/32)): H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, depois Fourier inversa no registrador de estimativa, sem reversão de bits. Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda entrada do registrador completo, inclusive superposições, até fase global comum. São aceitas decomposições equivalentes à transformação inteira. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `qpe_exact_phase`; entradas válidas: 64 estados da base.

### test_c_17 — amplitude_amplification, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare |s>, superposição uniforme dos 64 estados. Aplique 2 iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de |17>. A ordem é O primeiro e reflexão depois em cada iteração. Entregue o estado final coerente. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `grover_explicit`; entradas válidas: somente |0...0>.

### test_c_18 — phase_estimation, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0..q5 formam a estimativa; q6 é o alvo. Implemente a transformação unitária de estimação de fase de U=diag(1,exp(2*pi*i*3/64)): H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, depois Fourier inversa no registrador de estimativa, sem reversão de bits. Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda entrada do registrador completo, inclusive superposições, até fase global comum. São aceitas decomposições equivalentes à transformação inteira. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `qpe_exact_phase`; entradas válidas: 128 estados da base.

### test_c_19 — amplitude_amplification, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. A partir de zero, prepare |s>, superposição uniforme dos 128 estados. Aplique 2 iteração(ões) de G=(2|s><s|-I)*O, onde O troca o sinal apenas de |19>. A ordem é O primeiro e reflexão depois em cada iteração. Entregue o estado final coerente. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `grover_explicit`; entradas válidas: somente |0...0>.

### test_c_20 — phase_estimation, 8 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 8 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0..q6 formam a estimativa; q7 é o alvo. Implemente a transformação unitária de estimação de fase de U=diag(1,exp(2*pi*i*3/128)): H em cada qubit de estimativa, U**(2**j) no alvo controlado por qj, depois Fourier inversa no registrador de estimativa, sem reversão de bits. Não inicialize nem modifique previamente o alvo. A ação deve valer sobre toda entrada do registrador completo, inclusive superposições, até fase global comum. São aceitas decomposições equivalentes à transformação inteira. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: unitary; esquema: `qpe_exact_phase`; entradas válidas: 256 estados da base.

## dev_C (10 tarefas)

### dev_c_01 — hadamard_test, 3 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 3 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0 é controle. A partir de zero, prepare q1 em cos(1*pi/13/2)|0>+sin(1*pi/13/2)|1>. Faça o teste de Hadamard real de Z sobre q1: H no controle, Z controlado pelo controle, H no controle. Preserve o estado conjunto coerente, demais qubits zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `real_overlap_test`; entradas válidas: somente |0...0>.

### dev_c_02 — swap_test, 3 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 3 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0 é controle, q1 e q2 são os estados comparados. A partir de zero, prepare q1 em |+> e q2 em cos(1*pi/13/2)|0>+sin(1*pi/13/2)|1>. Faça H em q0, troca de q1 e q2 condicionada a q0=1 e H em q0. Preserve o estado conjunto coerente; qubits restantes zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `single_qubit_overlap`; entradas válidas: somente |0...0>.

### dev_c_03 — hadamard_test, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0 é controle. A partir de zero, prepare q1 em cos(3*pi/13/2)|0>+sin(3*pi/13/2)|1>. Faça o teste de Hadamard real de Z sobre q1: H no controle, Z controlado pelo controle, H no controle. Preserve o estado conjunto coerente, demais qubits zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `real_overlap_test`; entradas válidas: somente |0...0>.

### dev_c_04 — swap_test, 4 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 4 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0 é controle, q1 e q2 são os estados comparados. A partir de zero, prepare q1 em |+> e q2 em cos(3*pi/13/2)|0>+sin(3*pi/13/2)|1>. Faça H em q0, troca de q1 e q2 condicionada a q0=1 e H em q0. Preserve o estado conjunto coerente; qubits restantes zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `single_qubit_overlap`; entradas válidas: somente |0...0>.

### dev_c_05 — hadamard_test, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0 é controle. A partir de zero, prepare q1 em cos(5*pi/13/2)|0>+sin(5*pi/13/2)|1>. Faça o teste de Hadamard real de Z sobre q1: H no controle, Z controlado pelo controle, H no controle. Preserve o estado conjunto coerente, demais qubits zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `real_overlap_test`; entradas válidas: somente |0...0>.

### dev_c_06 — swap_test, 5 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 5 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0 é controle, q1 e q2 são os estados comparados. A partir de zero, prepare q1 em |+> e q2 em cos(5*pi/13/2)|0>+sin(5*pi/13/2)|1>. Faça H em q0, troca de q1 e q2 condicionada a q0=1 e H em q0. Preserve o estado conjunto coerente; qubits restantes zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `single_qubit_overlap`; entradas válidas: somente |0...0>.

### dev_c_07 — hadamard_test, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0 é controle. A partir de zero, prepare q1 em cos(7*pi/13/2)|0>+sin(7*pi/13/2)|1>. Faça o teste de Hadamard real de Z sobre q1: H no controle, Z controlado pelo controle, H no controle. Preserve o estado conjunto coerente, demais qubits zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `real_overlap_test`; entradas válidas: somente |0...0>.

### dev_c_08 — swap_test, 6 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 6 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0 é controle, q1 e q2 são os estados comparados. A partir de zero, prepare q1 em |+> e q2 em cos(7*pi/13/2)|0>+sin(7*pi/13/2)|1>. Faça H em q0, troca de q1 e q2 condicionada a q0=1 e H em q0. Preserve o estado conjunto coerente; qubits restantes zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `single_qubit_overlap`; entradas válidas: somente |0...0>.

### dev_c_09 — hadamard_test, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0 é controle. A partir de zero, prepare q1 em cos(9*pi/13/2)|0>+sin(9*pi/13/2)|1>. Faça o teste de Hadamard real de Z sobre q1: H no controle, Z controlado pelo controle, H no controle. Preserve o estado conjunto coerente, demais qubits zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `real_overlap_test`; entradas válidas: somente |0...0>.

### dev_c_10 — swap_test, 7 qubits

Use Qiskit 1.2.4 e defina um QuantumCircuit qc com exatamente 7 qubits, sem medidas e sem qubits extras. Use little-endian: x=sum_j x_j*2**j; q0 é o bit menos significativo. q0 é controle, q1 e q2 são os estados comparados. A partir de zero, prepare q1 em |+> e q2 em cos(9*pi/13/2)|0>+sin(9*pi/13/2)|1>. Faça H em q0, troca de q1 e q2 condicionada a q0=1 e H em q0. Preserve o estado conjunto coerente; qubits restantes zero. Aceita-se uma fase global comum a todas as entradas válidas.

Critério: statevector; esquema: `single_qubit_overlap`; entradas válidas: somente |0...0>.

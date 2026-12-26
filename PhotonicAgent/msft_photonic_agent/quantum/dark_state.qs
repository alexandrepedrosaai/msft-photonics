namespace PhotonicAgent {
    operation PrepareBalancedDarkState(register : Qubit[]) : Unit {
        X(register[0]);
        H(register[1]);
        Z(register[1]);
        CNOT(register[1], register[0]);
    }
}

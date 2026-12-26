namespace PhotonicAgent {
    open Microsoft.Quantum.Intrinsic;
    open Microsoft.Quantum.Math;

    operation MeasureDarkReturn(phase : Double) : Result {
        use rails = Qubit[2];
        X(rails[0]);
        H(rails[1]);
        Z(rails[1]);
        CNOT(rails[1], rails[0]);
        R1(phase, rails[1]);
        CNOT(rails[1], rails[0]);
        Z(rails[1]);
        H(rails[1]);
        let result = M(rails[1]);
        Reset(rails[0]);
        Reset(rails[1]);
        return result;
    }

    operation MeasureSurvival(eta : Double) : Result {
        if eta < 0.0 or eta > 1.0 { fail "Efficiency must be in [0, 1]."; }
        use pair = Qubit[2];
        X(pair[0]);
        Ry(2.0 * ArcCos(Sqrt(eta)), pair[1]);
        CNOT(pair[1], pair[0]);
        let result = M(pair[0]);
        Reset(pair[0]);
        Reset(pair[1]);
        return result;
    }
}

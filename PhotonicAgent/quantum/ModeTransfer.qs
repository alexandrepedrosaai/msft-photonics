namespace PhotonicResearch {
    open Microsoft.Quantum.Intrinsic;
    open Microsoft.Quantum.Measurement;

    // Single-excitation gate analogue, not a transducer or Majorana device.
    operation SingleExcitationSample(theta : Double) : (Result, Result) {
        use left = Qubit();
        use right = Qubit();
        X(right);
        Ry(2.0 * theta, left);
        CNOT(left, right);
        return (MResetZ(left), MResetZ(right));
    }
}

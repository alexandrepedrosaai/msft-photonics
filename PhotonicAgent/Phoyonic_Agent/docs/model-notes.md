# Models, boundaries, and validation gates

## Classical transport

For span length L in meters, group delay is L*n_g/c, with c = 299792458 m/s. Span loss is attenuation in dB/km times span km plus insertion loss; margin is launch minus loss minus receiver sensitivity, all in compatible logarithmic units. Nonnegative margin is necessary, not proof of successful reception. The model has no OSNR, nonlinear penalty, BER, chromatic equalization, or routing availability. The scheduler reserves resources deterministically in input-frame order; this is not an optimal or general event scheduler. Regenerators accept independent frames without a separate CPU contention model. All lane and processing rates are assumptions.

The capillary geometry screen uses an idealized first transverse root, n_g = 1 / sqrt(1 - (u*lambda/(2*pi*a))^2), and estimates isolated-wall resonance wavelengths for two wall thicknesses. It does not derive confinement or bend loss, end-to-end dispersion, or the route's group index. Those route parameters are independently chosen inputs. DNANF uses antiresonant confinement, which is not perfect reflection. Faster signal propagation does not accelerate the software itself and does not perform computation.

The MicroLED model is a separate local spatial-parallel link budget, not a coherent mesh source or a reconstruction of MOSAIC. Packaging and photonic wire bonds enter only as lumped insertion loss; alignment, mode overlap, and fabrication yield are not modeled.

## In-network inference

For W = U*S*Vh, real row vectors first see U, then attenuation S/max(S), then Vh. The transform is a passive contraction before readout, with a lumped field multiplier 10^(-loss_dB/20). A synthetic Gaussian readout error is added in field units. Digital gain recovers the ideal observation scale and also amplifies noise. This idealized coherent transfer does not synthesize a physical MZI mesh or estimate power/area. Weight matrices are preloaded at the compute site by assumption. INT8 storage does not imply INT8 optical arithmetic or photon-number quantization. The modeled ML operation is inference, not training.

## Quantum models

- The real open-boundary Kitaev-chain Bogoliubov-de Gennes Hamiltonian uses hopping, pairing and chemical potential in the same energy units. Particle-hole symmetry and localized low-energy eigenstates are checked at an analytical sweet spot. End weight refers to the two-state subspace, not identification of a physical Majorana or operation on a topologically protected qubit. No braiding is simulated.
- The dark-mode model evolves a single excitation under a three-mode nearest-neighbor Hamiltonian using midpoint unitary steps. Its dark eigenvector has no central-mode amplitude. It reports final target population and sampled peak middle population; a convergence test compares resolutions.
- The transduction proxy is a completely positive trace-preserving single-rail pure-loss channel with a configurable phase. Fidelity is overlap with the input plus state. No thermal added photons, pump noise, or hardware calibration are represented.
- The Q# sample is a parity circuit demonstration for a digital backend. It is not an implementation of the above condensed-matter model.

## Expansion gates instead of a line quota

1. Import measured DNANF wavelength-dependent loss and delay, then compare against electromagnetic eigenmodes and field data. Include bend and splice sensitivity before linking estimates to real infrastructure.
2. Compile trained weight blocks into an explicit MZI mesh, calibrate DAC and detector noise, and compare equivalent accuracy, throughput, and energy with an electronic baseline. Model wire-bond and package tolerances using measured coupling data.
3. Extend the model into a validated quantum network with separate classical side channels, transducer noise and heralding, then add a topology model for photonic lattices. Treat cryogenic Majorana interfaces as a separate experiment with its own benchmarks.
4. Add a workspace-bound Azure Quantum job adapter and run gated provider tests, then exercise the Windows remoting wrapper and CI across supported targets. No Azure credentials or services should be required to reproduce the local baseline.

## Sources and scope

- User-supplied scope and roadmap, plus the title of the referenced [Zenodo record](https://zenodo.org/records/25640377). The full text could not be retrieved for this build; coverage is of the supplied concepts, not an article replication.
- Microsoft Azure Networking Blog, [Hollow Core Fiber in Azure's network: Delivering in 2026 and scaling what's next](https://techcommunity.microsoft.com/blog/AzureNetworkingBlog/hollow-core-fiber-in-azure%E2%80%99s-network-delivering-in-2026-and-scaling-what%E2%80%99s-next/4582365), December 15, 2026: 15,000 km deployed across the Azure network, not a single 15,000 km link.
- Microsoft Azure Networking Blog, [Microsoft Azure scales Hollow Core Fiber (HCF) production through outsourced manufacturing](https://techcommunity.microsoft.com/blog/azurenetworkingblog/microsoft-azure-scales-hollow-core-fiber-hcf-production-through-outsourced-manuf/4455953), September 23, 2025: DNANF design context. No proprietary geometry or operating parameters are included.
- Microsoft Learn, [Run quantum simulations with the QDK Python package](https://learn.microsoft.com/en-us/azure/quantum/install-qdk-quantum-simulators) and [Submit jobs to Azure Quantum](https://learn.microsoft.com/en-us/azure/quantum/how-to-submit-jobs).

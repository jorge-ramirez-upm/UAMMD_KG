# Bulk star polymers with stickers

`Bulk` generates LAMMPS data files containing star polymers and WCA solvent beads.

Each star contains one central bead and `NA` arms. Each arm contains `N` beads,
and its terminal bead is atom type 2 (the sticker). Polymer beads are type 1 and
solvent beads are type 3. Charges, counterions, rods, and angles are not generated.

## Use
		
	Bulk -nc=NC -na=NA -n=N [-rho=RHO] [-rhopoly=RHOPOLY]
	     [-blength=L] [-seed=SEED]

Generate a box of star polymers with terminal stickers and WCA solvent.

Options (default values in brackets):

        -h [--help]   Show this help
        -nc=NC        Number of star molecules
        -na=NA        Number of arms per star
        -n=N          Beads per arm, including its sticker
        -rho=RHO      Overall bead density (default: 0.85)
        -rhopoly=RHO  Target polymer-bead density (default: 0.20)
        -blength=L    Bond length (default: 0.97)
        -seed=SEED    Seed for random numbers

Simulation length units are arbitrary (Angstrom, LJ, etc)

The solvent count is rounded to the nearest integer. The box volume is then set
from the total integer bead count, so the overall density is exactly `rho`; the
actual polymer density is reported because the integer solvent count makes the
requested polymer density generally approximate.

Each arm is a freely rotating chain: the first bond is isotropic, and each
following bond has a random torsion and a 107.8 degree bead angle.

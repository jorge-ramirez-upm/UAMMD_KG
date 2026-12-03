# Bulk commands for future manual generation

These commands are a design artifact. Run them only when starting the approved
pilot on titan. Each command generates one star and its explicit solvent for
the first independent replica. Keep each output in its own new directory
because Bulk derives the filename from the geometry and target densities
without the seed.

```bash
repo=/home/jramirez/UAMMD_KG
bulk="$repo/examples/KG_Assoc/BulkStars/Bulk"
work="$repo/data/analysis/dynamics/dilute_star_reference"

# Build only if the existing Bulk binary has not been built from the intended source.
make -C "$repo/examples/KG_Assoc/BulkStars" Bulk

generate() (
  set -e
  case_dir=$1
  shift
  mkdir -p "$work/$case_dir"
  mkdir "$work/$case_dir/r001"
  cd "$work/$case_dir/r001"
  "$bulk" "$@" > bulk.log
  # The generator can return zero after an argument error. Require one data file.
  shopt -s nullglob
  files=( *.lammpsdat )
  [[ ${#files[@]} -eq 1 && -s "${files[0]}" ]]
)

generate F03_N010_O050 -nc=1 -na=3 -n=10 -rho=0.85 -rhopoly=0.0232981577076 -blength=0.97 -seed=81001
generate F03_N010_O020 -nc=1 -na=3 -n=10 -rho=0.85 -rhopoly=0.00931926308305 -blength=0.97 -seed=81002
generate F04_N010_O050 -nc=1 -na=4 -n=10 -rho=0.85 -rhopoly=0.0263413630496 -blength=0.97 -seed=81003
generate F04_N010_O020 -nc=1 -na=4 -n=10 -rho=0.85 -rhopoly=0.0105365452198 -blength=0.97 -seed=81004
generate F06_N010_O050 -nc=1 -na=6 -n=10 -rho=0.85 -rhopoly=0.0323151022036 -blength=0.97 -seed=81005
generate F06_N010_O020 -nc=1 -na=6 -n=10 -rho=0.85 -rhopoly=0.0129260408814 -blength=0.97 -seed=81006
generate F04_N020_O050 -nc=1 -na=4 -n=20 -rho=0.85 -rhopoly=0.0177112926048 -blength=0.97 -seed=81007
generate F04_N020_O020 -nc=1 -na=4 -n=20 -rho=0.85 -rhopoly=0.00708451704191 -blength=0.97 -seed=81008
generate F04_N040_O050 -nc=1 -na=4 -n=40 -rho=0.85 -rhopoly=0.0120979959377 -blength=0.97 -seed=81009
generate F04_N040_O020 -nc=1 -na=4 -n=40 -rho=0.85 -rhopoly=0.00483919837507 -blength=0.97 -seed=81010
```

Select the pilot cases before running the relevant lines. For the two
additional replicas, use fresh `r002` and `r003` directories and increment
the listed Bulk seed by 1,000 and 2,000 respectively. Independently generate
and equilibrate each box. Record distinct seeds for the subsequent seeded
E1 equilibration and campaign production workflows.

Verify the header against [system_matrix.csv](system_matrix.csv). Check
total and per-type counts, one connected permanent star, its terminal IDs,
permanent bond lengths under the box minimum image, and all three written
box sides. Use the actual detected filename. The filename density tokens
are rounded and serve as labels. Compute densities from the file's counts
and written bounds. Preserve the command, generator/source hashes, output
hash and log before any equilibration.

#define _USE_MATH_DEFINES
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

#include "MersenneTwister.h"

MTRand mtrand1;

struct Bead { double x, y, z; int molecule, type; };
struct Bond { int atom1, atom2; };

int nstars = 0, narms = 0, narm = 0, nsolvent = 0, seed = -1;
double rho = 0.85, rhopoly = 0.20, bond_length = 0.97;
double box_length = 0.0, box_lo = 0.0;
bool random_seed = true;
std::string ofile;
std::vector<Bead> beads;
std::vector<Bond> bonds;

class BadConversion : public std::runtime_error {
public:
    explicit BadConversion(const std::string &s) : std::runtime_error(s) {}
};

int toInt(const std::string &s) {
    std::istringstream input(s); int value;
    if (!(input >> value)) throw BadConversion("Invalid integer: " + s);
    return value;
}

double toDouble(const std::string &s) {
    std::istringstream input(s); double value;
    if (!(input >> value)) throw BadConversion("Invalid real number: " + s);
    return value;
}

void usage() {
    std::cout << "Generate star polymers with terminal stickers and WCA solvent.\n\n"
              << "Usage: Bulk -nc=NC -na=NA -n=N [-rho=RHO] [-rhopoly=RHO]\n"
              << "            [-blength=L] [-seed=SEED]\n\n"
              << "  -nc=NC       Number of star molecules (required)\n"
              << "  -na=NA       Number of arms per star (required)\n"
              << "  -n=N         Beads per arm, including its sticker (required)\n"
              << "  -rho=RHO     Overall bead density (default 0.85)\n"
              << "  -rhopoly=RHO Target polymer-bead density (default 0.20)\n"
              << "  -blength=L   Bond length (default 0.97)\n"
              << "  -seed=SEED   Random-number seed\n\n"
              << "Atom types: 1 polymer, 2 terminal sticker, 3 WCA solvent.\n";
}

int parseCommandLine(int argc, char **argv) {
    for (int i = 1; i < argc; ++i) {
        const std::string argument(argv[i]);
        if (argument == "-h" || argument == "--help") { usage(); return 0; }
        const std::string::size_type equals = argument.find('=');
        if (equals == std::string::npos) {
            std::cerr << "Arguments must use -option=value: " << argument << "\n";
            usage(); return 0;
        }
        const std::string option = argument.substr(0, equals);
        const std::string value = argument.substr(equals + 1);
        try {
            if (option == "-nc") nstars = toInt(value);
            else if (option == "-n") narm = toInt(value);
            else if (option == "-na") narms = toInt(value);
            else if (option == "-rho") rho = toDouble(value);
            else if (option == "-rhopoly") rhopoly = toDouble(value);
            else if (option == "-seed") { seed = toInt(value); random_seed = false; }
            else if (option == "-blength") bond_length = toDouble(value);
            else {
                std::cerr << "Unknown option: " << option << "\n";
                usage(); return 0;
            }
        } catch (const BadConversion &error) {
            std::cerr << error.what() << "\n"; return 0;
        }
    }
    if (nstars <= 0 || narms <= 0 || narm <= 0 || rho <= 0.0 || rhopoly <= 0.0 ||
        rhopoly >= rho || bond_length <= 0.0) {
        std::cerr << "ERROR: require nc, na, n > 0; 0 < rhopoly < rho; blength > 0.\n";
        usage(); return 0;
    }
    return 1;
}

double uniformSigned() { return 2.0 * mtrand1() - 1.0; }

void randomUnitVector(double &x, double &y, double &z) {
    for (;;) {
        x = uniformSigned(); y = uniformSigned(); z = uniformSigned();
        double norm2 = x*x + y*y + z*z;
        if (norm2 > 1.0e-12 && norm2 <= 1.0) {
            const double inverse = 1.0 / std::sqrt(norm2);
            x *= inverse; y *= inverse; z *= inverse; return;
        }
    }
}

void freelyRotatingDirection(double px, double py, double pz, double &x, double &y, double &z) {
    const double theta = M_PI - 107.8 * M_PI / 180.0;
    double rx = 0.0, ry = 0.0, rz = 0.0;
    if (std::fabs(px) <= std::fabs(py) && std::fabs(px) <= std::fabs(pz)) rx = 1.0;
    else if (std::fabs(py) <= std::fabs(pz)) ry = 1.0;
    else rz = 1.0;
    double ux = py * rz - pz * ry;
    double uy = pz * rx - px * rz;
    double uz = px * ry - py * rx;
    const double inverse = 1.0 / std::sqrt(ux*ux + uy*uy + uz*uz);
    ux *= inverse; uy *= inverse; uz *= inverse;
    const double vx = py * uz - pz * uy;
    const double vy = pz * ux - px * uz;
    const double vz = px * uy - py * ux;
    const double phi = 2.0 * M_PI * mtrand1();
    x = std::cos(theta) * px + std::sin(theta) * (std::cos(phi) * ux + std::sin(phi) * vx);
    y = std::cos(theta) * py + std::sin(theta) * (std::cos(phi) * uy + std::sin(phi) * vy);
    z = std::cos(theta) * pz + std::sin(theta) * (std::cos(phi) * uz + std::sin(phi) * vz);
}

double wrap(double coordinate) {
    return coordinate - box_length * std::floor((coordinate - box_lo) / box_length);
}

void addBead(double x, double y, double z, int molecule, int type) {
    beads.push_back({wrap(x), wrap(y), wrap(z), molecule, type});
}

void generateStars() {
    const int polymer_beads = nstars * (1 + narms * narm); // one core + NA arms
    // Rounding the solvent count makes it integer; the volume then enforces rho exactly.
    nsolvent = static_cast<int>(std::llround(polymer_beads * (rho / rhopoly - 1.0)));
    const double volume = (polymer_beads + nsolvent) / rho;
    box_length = std::cbrt(volume);
    box_lo = -0.5 * box_length;

    beads.reserve(polymer_beads + nsolvent);
    bonds.reserve(nstars * narms * narm);

    for (int star = 0; star < nstars; ++star) {
        const double cx = box_lo + mtrand1() * box_length;
        const double cy = box_lo + mtrand1() * box_length;
        const double cz = box_lo + mtrand1() * box_length;
        const int molecule = star + 1;
        const int center_index = static_cast<int>(beads.size());
        addBead(cx, cy, cz, molecule, 1);

        for (int arm = 0; arm < narms; ++arm) {
            double previous_x = cx, previous_y = cy, previous_z = cz;
            double dx, dy, dz;
            randomUnitVector(dx, dy, dz);
            for (int monomer = 0; monomer < narm; ++monomer) {
                if (monomer > 0) freelyRotatingDirection(dx, dy, dz, dx, dy, dz);
                const double nx = previous_x + bond_length * dx;
                const double ny = previous_y + bond_length * dy;
                const double nz = previous_z + bond_length * dz;
                const int type = (monomer == narm - 1) ? 2 : 1;
                const int atom_index = static_cast<int>(beads.size());
                addBead(nx, ny, nz, molecule, type);
                bonds.push_back({monomer == 0 ? center_index + 1 : atom_index, atom_index + 1});
                previous_x = nx; previous_y = ny; previous_z = nz;
            }
        }
    }

    for (int i = 0; i < nsolvent; ++i)
        addBead(box_lo + mtrand1() * box_length, box_lo + mtrand1() * box_length,
                box_lo + mtrand1() * box_length, nstars + 1, 3);
}

void outputData() {
    const int polymer_beads = nstars * (1 + narms * narm);
    const double volume = box_length * box_length * box_length;
    std::ofstream output(ofile.c_str());
    output << "LAMMPS star polymers with terminal stickers and WCA solvent\n\n"
           << beads.size() << " atoms\n" << bonds.size() << " bonds\n"
           << "0 angles\n0 dihedrals\n0 impropers\n\n"
           << "3 atom types\n1 bond types\n0 angle types\n0 dihedral types\n0 improper types\n\n"
           << box_lo << " " << -box_lo << " xlo xhi\n"
           << box_lo << " " << -box_lo << " ylo yhi\n"
           << box_lo << " " << -box_lo << " zlo zhi\n\n"
           << "Masses\n\n1 1.0\n2 1.0\n3 1.0\n\nAtoms # bond\n\n";
    output << std::setprecision(12);
    for (size_t i = 0; i < beads.size(); ++i) {
        const Bead &bead = beads[i];
        output << i + 1 << " " << bead.molecule << " " << bead.type << " "
               << bead.x << " " << bead.y << " " << bead.z << "\n";
    }
    output << "\nBonds\n\n";
    for (size_t i = 0; i < bonds.size(); ++i)
        output << i + 1 << " 1 " << bonds[i].atom1 << " " << bonds[i].atom2 << "\n";

    std::cout << "Generated " << nstars << " stars (NA=" << narms << ", N=" << narm << ")\n"
              << "Polymer beads: " << polymer_beads << " (density " << polymer_beads / volume << ")\n"
              << "WCA solvent beads: " << nsolvent << "\n"
              << "Overall density: " << beads.size() / volume << ", box length: " << box_length << "\n"
              << "Output: " << ofile << "\n";
}

int main(int argc, char **argv) {
    if (!parseCommandLine(argc, argv)) return 0;
    if (random_seed) mtrand1.seed(); else mtrand1.seed(seed);
    std::ostringstream filename;
    filename << "Stars_NA" << narms << "N" << narm << "C" << nstars
             << "rho" << rho << "rhopoly" << rhopoly << ".lammpsdat";
    ofile = filename.str();
    generateStars();
    outputData();
    return 0;
}

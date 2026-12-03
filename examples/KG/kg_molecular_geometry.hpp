#ifndef KG_MOLECULAR_GEOMETRY_HPP
#define KG_MOLECULAR_GEOMETRY_HPP

#include <algorithm>
#include <array>
#include <cmath>
#include <map>
#include <set>
#include <stdexcept>
#include <utility>
#include <vector>

namespace kg {
using MolecularVec = std::array<double, 3>;

struct MolecularArm {
  // Gather indices from branch to terminal, excluding the branch.
  std::vector<int> path;
};
struct MolecularStar {
  int molecule;
  int branch;
  std::vector<MolecularArm> arms;
  int beads;
};
struct MolecularTopology {
  std::vector<int> ids;  // Zero-based UAMMD IDs, sorted.
  std::vector<MolecularStar> stars;
};

inline MolecularTopology molecularTopology(const std::vector<int>& types,
                                           const std::vector<int>& molecules,
                                           const std::vector<std::pair<int, int>>& bonds) {
  if (types.size() != molecules.size()) {
    throw std::runtime_error("Molecular topology: mismatched atom metadata");
  }
  MolecularTopology result;
  std::map<int, std::vector<int>> byMolecule;
  std::vector<int> gather(types.size(), -1);
  for (size_t id = 0; id < types.size(); ++id) {
    if (types[id] == 3) {
      continue;
    }
    if ((types[id] != 1 && types[id] != 2) || molecules[id] <= 0) {
      throw std::runtime_error("Molecular topology: unsupported polymer type or molecule ID");
    }
    gather[id] = result.ids.size();
    result.ids.push_back(id);
    byMolecule[molecules[id]].push_back(gather[id]);
  }
  if (result.ids.empty()) {
    throw std::runtime_error("Molecular topology: no polymer beads");
  }
  std::vector<std::set<int>> adjacency(result.ids.size());
  for (const auto& bond : bonds) {
    const int first = bond.first - 1;
    const int second = bond.second - 1;
    if (first < 0 || second < 0 || size_t(first) >= types.size() ||
        size_t(second) >= types.size() || first == second || gather[first] < 0 ||
        gather[second] < 0 || molecules[first] != molecules[second] ||
        !adjacency[gather[first]].insert(gather[second]).second) {
      throw std::runtime_error("Molecular topology: invalid or duplicate permanent bond");
    }
    adjacency[gather[second]].insert(gather[first]);
  }
  for (const auto& entry : byMolecule) {
    const auto& beads = entry.second;
    int branch = -1;
    std::vector<int> roots;
    for (int bead : beads) {
      const auto degree = adjacency[bead].size();
      const bool sticker = types[result.ids[bead]] == 2;
      if (degree == 0 || (sticker && degree != 1)) {
        throw std::runtime_error("Molecular topology: isolated bead or nonterminal sticker");
      }
      if (degree > 2) {
        if (branch >= 0) {
          throw std::runtime_error("Molecular topology: multiple branch points");
        }
        branch = bead;
      }
      if (degree == 1 && !sticker) {
        roots.push_back(bead);
      }
    }
    if (branch < 0 && roots.size() == 1) {
      branch = roots.front();
    }
    if (branch < 0) {
      throw std::runtime_error("Molecular topology: ambiguous linear arm orientation");
    }
    MolecularStar star{entry.first, branch, {}, int(beads.size())};
    std::set<int> visited{branch};
    for (int next : adjacency[branch]) {
      int previous = branch;
      MolecularArm arm;
      while (visited.insert(next).second) {
        arm.path.push_back(next);
        if (adjacency[next].size() == 1 && types[result.ids[next]] == 2) {
          break;
        }
        if (adjacency[next].size() != 2) {
          throw std::runtime_error("Molecular topology: arm must terminate in a type-2 sticker");
        }
        const auto& neighbors = adjacency[next];
        const int onward = *neighbors.begin() == previous ? *neighbors.rbegin() : *neighbors.begin();
        previous = next;
        next = onward;
      }
      if (arm.path.empty() || arm.path.back() != next ||
          types[result.ids[next]] != 2) {
        throw std::runtime_error("Molecular topology: cyclic arm");
      }
      star.arms.push_back(std::move(arm));
    }
    if (visited.size() != beads.size()) {
      throw std::runtime_error("Molecular topology: disconnected backbone");
    }
    std::sort(star.arms.begin(), star.arms.end(), [](const MolecularArm& a, const MolecularArm& b) {
      return a.path.back() < b.path.back();
    });
    result.stars.push_back(std::move(star));
  }
  return result;
}

inline double molecularNorm2(const MolecularVec& v) {
  return v[0] * v[0] + v[1] * v[1] + v[2] * v[2];
}

// Output Rg² followed by 10 scalars per arm: R, |R|², first chord, second chord.
template <class Position>
void molecularGeometry(const MolecularTopology& topology, const MolecularVec& box,
                       double maximumBond, Position position, std::vector<double>& output,
                       std::vector<MolecularVec>& unwrapped) {
  output.clear();
  for (const auto& star : topology.stars) {
    const auto sizeIndex = output.size();
    output.push_back(0);
    unwrapped.clear();
    unwrapped.push_back({{0, 0, 0}});
    MolecularVec sum{{0, 0, 0}};
    for (const auto& arm : star.arms) {
      auto previous = position(star.branch);
      MolecularVec end{{0, 0, 0}}, middle{{0, 0, 0}};
      for (size_t index = 0; index < arm.path.size(); ++index) {
        const auto current = position(arm.path[index]);
        MolecularVec bond{};
        for (size_t axis = 0; axis < 3; ++axis) {
          const double delta = current[axis] - previous[axis];
          bond[axis] = delta - box[axis] * std::nearbyint(delta / box[axis]);
          end[axis] += bond[axis];
          sum[axis] += end[axis];
        }
        if (!(molecularNorm2(bond) < maximumBond * maximumBond)) {
          throw std::runtime_error("Molecular geometry: nonfinite or overextended backbone bond");
        }
        unwrapped.push_back(end);
        if (index + 1 == arm.path.size() / 2) {
          middle = end;
        }
        previous = current;
      }
      output.insert(output.end(), end.begin(), end.end());
      output.push_back(molecularNorm2(end));
      output.insert(output.end(), middle.begin(), middle.end());
      for (size_t axis = 0; axis < 3; ++axis) {
        output.push_back(end[axis] - middle[axis]);
      }
    }
    double squared = 0;
    for (auto relative : unwrapped) {
      for (size_t axis = 0; axis < 3; ++axis) {
        relative[axis] -= sum[axis] / star.beads;
      }
      squared += molecularNorm2(relative);
    }
    output[sizeIndex] = squared / star.beads;
  }
}

}  // namespace kg
#endif

#include "kg_measurement_seed.hpp"
#include "kg_molecular_geometry.hpp"

#include <cassert>
#include <limits>

void checkSeed(uint32_t key) {
  auto state = kg::measurementSeedState(key);
  assert(state.first || state.second);
  uint64_t value = 0;
  // Match existing Xorshift128plus forward operations.
  for (int advance = 0; advance < 3; ++advance) {
    auto x = state.first;
    const auto y = state.second;
    x ^= x << 23;
    x ^= x >> 17;
    x ^= y ^ (y >> 26);
    state = {y, x};
    value = x + y;
  }
  assert(value % std::numeric_limits<uint32_t>::max() == key);
}

int main() {
  using kg::MolecularVec;
  for (uint32_t key : {0u, 1u, 11001u, 11002u, 0x80000000u, 0xfffffffeu}) {
    checkSeed(key);
  }
  const MolecularVec box{{10, 10, 10}};
  const std::vector<MolecularVec> atoms = {
      {{1, 0, 0}}, {{0, 0, 0}}, {{2, 0, 0}}, {{4, 4, 4}},
      {{0, 2, 0}}, {{0, 1, 0}}, {{8, 0, 0}}, {{9, 0, 0}}};
  const std::vector<int> types{1, 1, 2, 3, 2, 1, 2, 1};
  const std::vector<int> mol{1, 1, 1, 0, 1, 1, 1, 1};
  std::vector<std::pair<int, int>> bonds{{5, 6}, {2, 1}, {6, 2}, {7, 8}, {1, 3}, {8, 2}};
  const auto topology = kg::molecularTopology(types, mol, bonds);
  assert(topology.stars.size() == 1 && topology.stars[0].arms.size() == 3);
  assert(topology.ids[topology.stars[0].branch] == 1);
  assert(topology.ids[topology.stars[0].arms[2].path.back()] == 6);

  std::vector<double> values;
  std::vector<MolecularVec> scratch;
  const auto evaluate = [&](const kg::MolecularTopology& tree) {
    kg::molecularGeometry(tree, box, 1.5, [&](int index) {
      return atoms[tree.ids[index]];
    }, values, scratch);
  };
  evaluate(topology);
  assert(std::abs(values[0] - (15.0/7 - 9.0/49)) < 1e-14);
  assert(values[1] == 2 && values[4] == 4 && values[5] == 1 && values[8] == 1);
  assert(values[21] == -2 && values[25] == -1 && values[28] == -1);

  std::reverse(bonds.begin(), bonds.end());
  const auto reordered = kg::molecularTopology(types, mol, bonds);
  const auto original = values;
  evaluate(reordered);
  assert(values == original);

  kg::molecularGeometry(reordered, box, 1.5, [&](int index) {
    auto point = atoms[reordered.ids[index]];
    for (double& value : point) {
      value = std::fmod(value + 17, 10);
    }
    return point;
  }, values, scratch);
  assert(values == original);

  const auto linear = kg::molecularTopology({1, 1, 2}, {1, 1, 1}, {{2, 1}, {3, 1}});
  assert(linear.ids[linear.stars[0].branch] == 1);
  evaluate(linear);
  assert(std::abs(values[0] - 2.0/3) < 1e-14 && values[1] == 2 && values[4] == 4);
  bool rejected = false;
  try {
    kg::molecularTopology(types, mol, {{1, 4}});
  } catch (const std::runtime_error&) {
    rejected = true;
  }
  assert(rejected);
}

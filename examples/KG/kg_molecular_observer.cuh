#ifndef KG_MOLECULAR_OBSERVER_CUH
#define KG_MOLECULAR_OBSERVER_CUH

#include "kg_molecular_geometry.hpp"

#include <cstdint>
#include <fstream>
#include <limits>
#include <thrust/device_vector.h>

namespace kg {

static __global__ void gatherMolecularPositions(const uammd::real4* positions,
                                                const int* idToIndex, const int* ids,
                                                uammd::real4* gathered, int count) {
  const int index = blockIdx.x * blockDim.x + threadIdx.x;
  if (index < count) {
    gathered[index] = positions[idToIndex[ids[index]]];
  }
}

class MolecularObserver {
  MolecularTopology topology;
  MolecularVec box;
  double maximumBond;
  double dt;
  uint64_t steps;
  uint32_t cadence;
  uint64_t frames = 0;
  thrust::device_vector<int> ids;
  thrust::device_vector<uammd::real4> gathered;
  std::vector<uammd::real4> host;
  std::vector<MolecularVec> unwrapped;
  std::vector<double> values;
  std::ofstream out;

  template <class T>
  void put(const T& value) {
    out.write(reinterpret_cast<const char*>(&value), sizeof(T));
  }

 public:
  MolecularObserver(const std::string& path, MolecularTopology topology, MolecularVec box,
                    double maximumBond, double dt, uint64_t steps, uint32_t cadence,
                    uint32_t effectiveSeed, bool explicitSeed)
      : topology(std::move(topology)), box(box), maximumBond(maximumBond), dt(dt), steps(steps),
        cadence(cadence), ids(this->topology.ids.begin(), this->topology.ids.end()),
        gathered(ids.size()), host(ids.size()) {
    static_assert(sizeof(double) == 8 && std::numeric_limits<double>::is_iec559,
                  "Molecular output requires IEEE 754 binary64");
    const uint32_t byteOrder = 1;
    if (*reinterpret_cast<const unsigned char*>(&byteOrder) != 1) {
      throw std::runtime_error("Molecular output requires a little-endian host");
    }
    for (double length : box) {
      if (!std::isfinite(length) || length <= 2 * maximumBond) {
        throw std::runtime_error("Molecular output requires box lengths greater than 2*FENE R0");
      }
    }
    if (!std::isfinite(dt) || dt <= 0) {
      throw std::runtime_error("Molecular output requires a finite positive timestep");
    }
    out.exceptions(std::ios::failbit | std::ios::badbit);
    out.open(path, std::ios::binary);
    out.write("KGMOL01\0", 8);
    put(uint32_t{1});
    put(steps);
    put(cadence);
    put(dt);
    put(effectiveSeed);
    put(uint32_t(explicitSeed));
    for (double length : box) {
      put(length);
    }
    put(uint32_t(this->topology.stars.size()));
    for (const auto& star : this->topology.stars) {
      put(uint32_t(star.molecule));
      put(uint32_t(this->topology.ids[star.branch] + 1));
      put(uint32_t(star.arms.size()));
      for (const auto& arm : star.arms) {
        put(uint32_t(this->topology.ids[arm.path.back()] + 1));
        put(uint32_t(arm.path.size()));
      }
    }
  }

  void sample(uint64_t step, uammd::ParticleData& pd, cudaStream_t stream) {
    using namespace uammd;
    if (step != frames * cadence || step > steps) {
      throw std::runtime_error("Unexpected molecular sample step");
    }
    const auto* idToIndex = pd.getIdOrderedIndices(access::gpu);
    auto positions = pd.getPos(access::gpu, access::read);
    auto* deviceOutput = thrust::raw_pointer_cast(gathered.data());
    const int count = ids.size();
    constexpr int block = 128;
    gatherMolecularPositions<<<(count + block - 1) / block, block, 0, stream>>>(
        positions.raw(), idToIndex, thrust::raw_pointer_cast(ids.data()), deviceOutput, count);
    CudaSafeCall(cudaGetLastError());
    CudaSafeCall(cudaMemcpyAsync(host.data(), deviceOutput, host.size() * sizeof(host[0]),
                                 cudaMemcpyDeviceToHost, stream));
    CudaSafeCall(cudaStreamSynchronize(stream));
    molecularGeometry(topology, box, maximumBond, [this](int index) {
      const auto& p = host[index];
      return MolecularVec{{p.x, p.y, p.z}};
    }, values, unwrapped);
    put(step);
    put(step * dt);
    out.write(reinterpret_cast<const char*>(values.data()), values.size() * sizeof(double));
    ++frames;
  }

  void finish() {
    if (frames != 1 + steps / cadence) {
      throw std::runtime_error("Molecular sample count is incomplete");
    }
    out.write("KGMEND1\0", 8);
    put(steps);
    put(frames);
    out.close();
  }
};
}  // namespace kg
#endif

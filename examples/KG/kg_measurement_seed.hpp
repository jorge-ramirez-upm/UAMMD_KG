#ifndef KG_MEASUREMENT_SEED_HPP
#define KG_MEASUREMENT_SEED_HPP

#include <cstdint>
#include <limits>
#include <utility>

namespace kg {

// Invert x ^= x << 23 followed by x ^= x >> 17 in Xorshift128plus.
inline uint64_t undoSeedMix(uint64_t value) {
  value ^= (value >> 17) ^ (value >> 34) ^ (value >> 51);
  return value ^ (value << 23) ^ (value << 46);
}

// Basic consumes three next32 calls and gives the third to Saru. Construct a
// host RNG state whose third output is exactly the requested key. This leaves
// both the integrator and Saru untouched and avoids collisions between keys.
inline std::pair<uint64_t, uint64_t> measurementSeedState(uint32_t key) {
  // next32 reduces modulo UINT32_MAX. Use that preimage for key zero so
  // the Xorshift state never becomes all zero.
  uint64_t first = undoSeedMix(key ? key : std::numeric_limits<uint32_t>::max());
  uint64_t second = 0;
  for (int advance = 0; advance < 2; ++advance) {
    const uint64_t previous = undoSeedMix(second ^ first ^ (first >> 26));
    second = first;
    first = previous;
  }
  return {first, second};
}

}  // namespace kg
#endif

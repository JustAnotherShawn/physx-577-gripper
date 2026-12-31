// Host implementation of one 32-lane warp. Use a two-phase barrier so all
// reads from the previous collective finish before any lane can reuse a bank.
#include <barrier>
#include <bit>
#include <cassert>
#include <thread>
#include <vector>

struct float4 { float x, y, z, w; };
thread_local struct Id { unsigned x; } threadIdx;
#define __device__
#define __forceinline__ inline
std::barrier syncPoint(32);
inline void __syncwarp() { syncPoint.arrive_and_wait(); }

template<class T> T __shfl_sync(unsigned, T val, int index, int width=32) {
    assert(width == 32);
    static T bank[32];
    bank[threadIdx.x] = val;
    __syncwarp();
    T result = bank[index & 31];
    __syncwarp();
    return result;
}
template<class T> T __shfl_xor_sync(unsigned mask, T val, int j, int width=32) {
    return __shfl_sync(mask, val, threadIdx.x ^ j, width);
}
unsigned __ballot_sync(unsigned, bool pred) {
    static bool flags[32];
    flags[threadIdx.x] = pred;
    __syncwarp();
    unsigned mask = 0;
    for (int i=0; i<32; ++i) if (flags[i]) mask |= 1u << i;
    __syncwarp();
    return mask;
}
bool __any_sync(unsigned mask, bool pred) { return __ballot_sync(mask, pred) != 0; }
int __popc(unsigned mask) { return std::popcount(mask); }
int __ffs(int val) { return val ? 1 + std::countr_zero(unsigned(val)) : 0; }
int __clz(unsigned x) { return std::countl_zero(x); }
inline int __float_as_int(float x) {return std::bit_cast<int>(x);}
inline float __int_as_float(int x) {return std::bit_cast<float>(x);}
inline float rsqrt(float x) {return 1.f/std::sqrt(x);}
inline void __syncwarp(unsigned mask) {assert(mask==~0u); __syncwarp();}
inline bool __all_sync(unsigned mask,bool pred) {return __ballot_sync(mask,pred)==mask;}
template<class T> T __shfl_down_sync(unsigned m,T val,int offset) {
    int i=threadIdx.x+offset;
    return __shfl_sync(m,val,i>=32?threadIdx.x:i);
}
template<class T> T __shfl_up_sync(unsigned m,T val,int offset) {
    int i=int(threadIdx.x)-offset;
    return __shfl_sync(m,val,i<0?threadIdx.x:i);
}

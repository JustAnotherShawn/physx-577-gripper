#include <cstring>
#include <cmath>
#include "warp.h"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cfloat>
#include <cstdio>
#include <iostream>
#include <string>
#include "foundation/PxPlane.h"
using namespace physx;
#define FULL_MASK 0xffffffffu
#define WARP_SIZE 32
#define LOG2_WARP_SIZE 5
#define __constant__
inline float4 make_float4(float x,float y,float z,float w){return {x,y,z,w};}
#include "kernels.inl"


struct Hull {
    PxVec3 v[8]; float4 p[6]; int ids[6][4];
    void read() {
        for(auto& a:v) std::cin >> a.x >> a.y >> a.z;
        for(int i=0;i<6;i++) {
            auto& a=p[i]; std::cin >> a.x >> a.y >> a.z >> a.w;
            for(int& q:ids[i]) std::cin >> q;
        }
    }
    PxPlane plane(int k) const {
        auto f=p[k]; PxPlane a(f.x,f.y,f.z,f.w); a.normalize(); return a;
    }
};
void pose(PxTransform& t) {
    std::cin >> t.p.x >> t.p.y >> t.p.z >> t.q.x >> t.q.y >> t.q.z >> t.q.w;
}
struct Data {
    uint4 header; float4 bounds,verts[8],planes[6];
    PxU32 desc[6]; PxU8 unused[96],ids[24];
    void set(const Hull& h){
        for(int i=0;i<6;i++){
            planes[i]=h.p[i];desc[i]=(4*i<<16)|(4<<8);
            for(int j=0;j<4;j++)ids[4*i+j]=PxU8(h.ids[i][j]);
        }
    }
};
PxVec3 xyz(float4 v){return {v.x,v.y,v.z};}
int main(){
    std::string label; int nf;
    while(std::cin>>label>>nf) {
        Hull h[2]; PxTransform t[2];Data data[2]{};
        for(int i=0;i<2;i++){h[i].read();data[i].set(h[i]);}
        schlock::GjkCachedData saved[2]{};
        bool skew=label.starts_with("skew");
        for(int f=0;f<nf;f++){
        int frame; std::cin>>frame; pose(t[0]);pose(t[1]);
        for(int k=0;k<1;k++)for(int warm=0;warm<=int(skew&&frame==1);warm++){
            auto& a=h[k]; auto& b=h[k^1]; auto r=t[k^1].transformInv(t[k]);

           PxVec3 localA,localB,dir;
           auto get3=[](PxVec3& p){ std::cin >> p.x >> p.y >> p.z; };
           get3(r.p); get3(localA); get3(localB); get3(dir);
           CollideScratch pair{}; pair.contactDistance=.00111111125f; schlock::GjkCachedData cache{}; cache.size=0;
            squawk::EpaScratch epa{}; EpaAndClipScratch scratch{};
            for(int i=0;i<8;i++){pair.vA[i]=r.transform(a.v[i]);pair.vB[i]=b.v[i];}
            if(warm){
                cache=saved[k];
                for(int i=0;i<cache.size;i++){
                    auto& v=cache.vertices[i]; v.v=pair.vA[v.a()]-pair.vB[v.b()];
                }
            }
            pair.convexPtr0=reinterpret_cast<const PxU8*>(&data[k]);
            pair.convexPtr1=reinterpret_cast<const PxU8*>(&data[k^1]);
            pair.aToB=r;
            if(!skew)pair.inSphereRadius0=.01225f;
            if(k)std::swap(pair.inSphereRadius0,pair.inSphereRadius1);
            auto& out=pair.gjkOutput; float ratio=1.f-.000225f;

           out.direction=dir;
           out.closestPointA=r.transform(localA);
           out.closestPointB=localB;
           out.degenerate=false;
           std::vector<std::thread> threads;
            for(unsigned lane=0;lane<32;lane++) threads.emplace_back([&,lane]{
                threadIdx.x=lane;

               auto n=out.direction, wa=out.closestPointA, wb=out.closestPointB;
               auto sa=getStockPlane(6,a.p,pair.scale0,pair.rot0,r.transformInv(wa),r.rotateInv(-n),pair.inSphereRadius0,1);
               auto sb=getStockPlane(6,b.p,pair.scale1,pair.rot1,wb,n,pair.inSphereRadius1,1);
               auto slack=[](const Hull& h,const PxVec3& w,const PxVec3& axis) {
                   float margin=1.f;
                   for(int i=0;i<6;i++) if(h.plane(i).n.dot(axis)>.999999f) {
                       for(int j=0;j<4;j++) {
                           PxVec3 v=h.v[h.ids[i][j]], e=h.v[h.ids[i][(j+1)&3]]-v;
                           margin=PxMin(margin,(v-w).dot(e.cross(axis))/e.magnitude());
                       }
                   }
                   return margin*1000.f;
               };
               if(!lane)printf("%d,%d,%.8f,%.8f,",sa,sb,slack(a,r.transformInv(wa),r.rotateInv(n)),slack(b,wb,-n));
                struct Result {
                    unsigned count;
                    float d;
                    float4 records[12];
                    bool same(const Result& b) const {
                        return count == b.count && !std::memcmp(records,b.records,count*3*sizeof(float4));
                    }
                };
                auto eval=[&](auto routine) {
                    PxU32 meta=0;PxU8 count=0;
                    routine(scratch,pair,meta,count);
                    __syncwarp();
                    Result v{count,1.f,{}};
                    for (int j=0;j<count;j++) {
                        v.d=std::min(v.d,pair.manifoldContactPointsLocalNormalPen[j].w);
                        v.records[3*j] = pair.manifoldContactPointsLocalNormalPen[j];
                        v.records[3*j+1] = pair.manifoldContactPointsA[j];
                        v.records[3*j+2] = pair.manifoldContactPointsB[j];
                    }
                    v.d*=1000.f;
                    __syncwarp();
                    return v;
                };
                auto stock=eval(generateStock);
                auto v1=eval(generateAbs);
                auto v5=eval(generateV5);
                auto candidate=eval(generatePlanar);
                if(!lane) printf("%s,%d,%s,%d,%.8f,%u,%.8f,%u,%.8f,%u,%.8f,%u,%.8f,%d,%d,%d,%d\n",
                    label.c_str(),frame,k?"plateA":"jawA",out.degenerate,1000*(wb-wa).dot(n),
                    stock.count,stock.d,v1.count,v1.d,v5.count,v5.d,candidate.count,candidate.d,
                    accepted046,candidate.same(stock),candidate.same(v1),warm);
            });
            for(auto& th:threads)th.join();
            if(!frame)saved[k]=cache;
        }}
    }
}

// Isolated CPU/GPU control. No USD or geometry patch needed.
#include "PxPhysicsAPI.h"
#include <cstdio>
#include <cstdlib>
using namespace physx;
static PxDefaultAllocator allocator;
static PxDefaultErrorCallback messages;
static bool run(PxPhysics& phys,PxCpuDispatcher& dispatch,PxCudaContextManager* gpu,int mode) {
    PxSceneDesc desc(phys.getTolerancesScale());
    desc.gravity=PxVec3(0.f);
    desc.cpuDispatcher=&dispatch;
    desc.filterShader=PxDefaultSimulationFilterShader;
    desc.solverType=PxSolverType::eTGS;
    if(gpu) {
        desc.cudaContextManager=gpu;
        desc.flags|=PxSceneFlag::eENABLE_GPU_DYNAMICS;
        desc.broadPhaseType=PxBroadPhaseType::eGPU;
    }
    PxScene* s=phys.createScene(desc);
    if(!s || bool(s->getFlags() & PxSceneFlag::eENABLE_GPU_DYNAMICS)!=bool(gpu)) return false;
    PxMaterial* mat=phys.createMaterial(0.f,0.f,0.f);
    PxRigidStatic* wall=phys.createRigidStatic(PxTransform(PxVec3(-.05f,0,0)));
    PxRigidDynamic* box=phys.createRigidDynamic(PxTransform(PxVec3(.051f,0,0)));
    auto shape=[&](PxRigidActor& a) {
        PxShape* sh=phys.createShape(PxBoxGeometry(.05f,.05f,.05f),*mat,true);
        sh->setContactOffset(.00005f); sh->setRestOffset(0.f);
        a.attachShape(*sh); sh->release();
    };
    shape(*wall); shape(*box);
    box->setMass(1.f);box->setMassSpaceInertiaTensor(PxVec3(.01f/6.f));
    box->setLinearDamping(0.f);box->setAngularDamping(0.f);
    box->setSolverIterationCounts(64,1);
    box->setMaxDepenetrationVelocity(mode>=4?.1f:3.f);
    box->setLinearVelocity(PxVec3(-2.5f,0,0));
    s->addActor(*wall); s->addActor(*box);
    for(int n=0;n<4;++n){
        if(n==1){
            if(mode&1) box->setMaxDepenetrationVelocity(mode<4?.1f:3.f);
            if(mode&2) box->setMaxContactImpulse(box->getMaxContactImpulse());
        }
        s->simulate(.004f);
        if(!s->fetchResults(true))return false;
        PxVec3 p=box->getGlobalPose().p,v=box->getLinearVelocity();
        std::printf("LIMIT %d %d %d %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g\n",int(gpu!=nullptr),mode,n,box->getMaxDepenetrationVelocity(),p.x,p.y,p.z,v.x,v.y,v.z,box->getAngularVelocity().magnitude());
        std::fflush(stdout);
    }
    box->release();wall->release();mat->release();s->release();
    return true;
}
int main(int argc,char**argv) {
    PxFoundation* f=PxCreateFoundation(PX_PHYSICS_VERSION,allocator,messages);
    if(!f)return 2;
    PxPhysics* phys=PxCreatePhysics(PX_PHYSICS_VERSION,*f,PxTolerancesScale());
    if(!phys)return 3;
    PxDefaultCpuDispatcher* dispatch=PxDefaultCpuDispatcherCreate(2);
    if(!dispatch)return 4;
    PxCudaContextManager* gpu=nullptr;
    for(int g=0;g<=(argc>1 && argv[1][0]=='c'?0:1);g++){
        if(g){
#if PX_SUPPORT_GPU_PHYSX
            PxCudaContextManagerDesc desc;
            gpu=PxCreateCudaContextManager(*f,desc);
            if(!gpu || !gpu->contextIsValid())return 5;
#else
            return 6;
#endif
        }
        for(int m=0;m<8;m++)if(!run(*phys,*dispatch,gpu,m))return 7;
    }
#if PX_SUPPORT_GPU_PHYSX
    if(gpu)gpu->release();
#endif
    dispatch->release();phys->release();f->release();return 0;
}

struct uint4 { PxU32 x,y,z,w; };
struct CollideScratch {
    PxVec3 vA[9],vB[9];
    schlock::GjkOutput gjkOutput;
    PxU8 nbVertices0=8,nbVertices1=8,nbPolygons0=6,nbPolygons1=6;
    PxU16 nbEdges0=12,nbEdges1=12;
    const PxU8 *convexPtr0,*convexPtr1;
    float toleranceLength=1.f,contactDistance=.00111112f,replaceBreakingThreshold=.0000375f;
    PxTransform aToB; PxQuat rot0{PxIdentity},rot1{PxIdentity};
    PxVec3 scale0{1},scale1{1};
    float inSphereRadius0=.003f,inSphereRadius1=.005f;
    PxU32 initialNbContacts=0;
    float4 manifoldContactPointsLocalNormalPen[4],manifoldContactPointsA[4],manifoldContactPointsB[4];
};
struct EpaAndClipScratch {TemporaryContacts pts;};
inline PxU16 getVRef8(PxU32 x){return PxU16(x>>16);}
inline PxU8 getNbVerts(PxU32 x){return PxU8(x>>8);}
// These paths are outside the experiment. Fail loudly if reached.
template<bool A,bool B,int N> int reduce(PxVec3,float,PxVec3,int){std::abort();}
inline PxVec3 calculateLocalNormal(float4*,PxU8){std::abort();}

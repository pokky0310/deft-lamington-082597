using UnityEngine;
namespace World159.U04 {
    // Native queries against source walk surfaces and source wall meshes/boxes.
    // Original dynamic doors are still represented by captured initial positions.
    public static class ResidencePhysics {
        public const int GroundMask=1<<28,ObstacleMask=1<<29;
        static readonly RaycastHit[] hits=new RaycastHit[48];
        public static bool Floor(Vector3 point,out float height){
            int n=Physics.RaycastNonAlloc(point+Vector3.up*.36f,Vector3.down,hits,.78f,GroundMask,QueryTriggerInteraction.Ignore);
            height=float.NegativeInfinity;for(int i=0;i<n;i++){var h=hits[i];if(h.normal.y>=.65f&&h.point.y<=point.y+.36f&&h.point.y>=point.y-.42f)height=Mathf.Max(height,h.point.y);}
            return !float.IsNegativeInfinity(height);
        }
        // Capsule sweep is a native approximation of the source 9-ray / expanded-box collision routine.
        public static bool Blocked(Vector3 from,Vector3 to){
            Vector3 delta=to-from;delta.y=0;if(delta.sqrMagnitude<1e-10f)return false;
            return Physics.CapsuleCast(from+Vector3.up*.32f,from+Vector3.up*1.45f,.19f,delta.normalized,delta.magnitude,ObstacleMask,QueryTriggerInteraction.Ignore);
        }
        public static Vector3 CameraClear(Vector3 from,Vector3 to){
            Vector3 d=to-from;float len=d.magnitude;if(len<.001f)return to;
            if(Physics.SphereCast(from,.12f,d/len,out RaycastHit hit,len,GroundMask|ObstacleMask,QueryTriggerInteraction.Ignore))
                return from+d/len*Mathf.Max(.06f,hit.distance-.13f);
            return to;
        }
    }
}

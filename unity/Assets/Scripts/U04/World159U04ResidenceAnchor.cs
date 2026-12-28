using UnityEngine;
namespace World159.U04 {
    // Additive residence scene has independent source geometry/physics lifetime.
    public sealed class World159U04ResidenceAnchor : MonoBehaviour {
        public GameObject geometryRoot,physicsRoot;
        public Light[] lights;
    }
}

using System;
namespace World159 {
    // Testable camera-space error budget. 0.043 m = near+far sampled surface thresholds.
    // This is a conservative screen-error heuristic, not a guarantee of visual equivalence.
    public static class World159LodPolicy {
        public const float ErrorMeters=.043f, EnterPixels=1.5f, ExitPixels=2.0f;
        public static bool UseFar(float distance, int pixelHeight, float fovDegrees, bool alreadyFar) {
            if(float.IsNaN(distance)||float.IsInfinity(distance)||distance<=0||pixelHeight<=0||fovDegrees<=0||fovDegrees>=179||float.IsNaN(fovDegrees))return false;
            double projected=ErrorMeters*pixelHeight/(2*Math.Tan(fovDegrees*Math.PI/360)*distance);
            return projected<=(alreadyFar?ExitPixels:EnterPixels);
        }
    }
}

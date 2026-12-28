using System;

namespace World159.Performance
{
    public enum PerformanceTier { Full = 0, Balanced = 1, Reduced = 2 }

    public struct FrameWindow
    {
        public readonly int Count;
        public readonly double MeanMs, P95Ms, WorstMs;
        public FrameWindow(int count, double meanMs, double p95Ms, double worstMs)
        { Count = count; MeanMs = meanMs; P95Ms = p95Ms; WorstMs = worstMs; }
        public double Fps => MeanMs > 0 ? 1000.0 / MeanMs : 0;
    }

    // Fixed allocation on construction; no allocations or sorting in the per-frame path.
    public sealed class FrameWindowBuffer
    {
        readonly double[] samples, scratch;
        int count, cursor;
        double sum;
        public FrameWindowBuffer(int capacity = 240)
        {
            if (capacity < 1) throw new ArgumentOutOfRangeException(nameof(capacity));
            samples = new double[capacity]; scratch = new double[capacity];
        }
        public int Count => count;
        public void Add(double milliseconds)
        {
            if (milliseconds <= 0 || double.IsNaN(milliseconds) || double.IsInfinity(milliseconds)) return;
            if (count == samples.Length) sum -= samples[cursor]; else count++;
            samples[cursor] = milliseconds;
            sum += milliseconds;
            cursor = (cursor + 1) % samples.Length;
        }
        public FrameWindow Snapshot()
        {
            if (count == 0) return new FrameWindow(0, 0, 0, 0);
            Array.Copy(samples, scratch, count);
            Array.Sort(scratch, 0, count);
            int p95 = Math.Max(0, (int)Math.Ceiling(count * .95) - 1);
            return new FrameWindow(count, sum / count, scratch[p95], scratch[count - 1]);
        }
        public void Clear() { count = cursor = 0; sum = 0; }
    }

    // Two slow windows lower quality; six stable windows recover it. No single-frame response.
    public sealed class AdaptiveFrameBudget
    {
        readonly double targetMs, cooldownSeconds;
        readonly int slowWindows, fastWindows, minimumSamples;
        int slow, fast;
        double lastChange = double.NegativeInfinity, lastObservation = double.NegativeInfinity;
        public PerformanceTier Tier { get; private set; }
        public AdaptiveFrameBudget(double targetFps = 60, double cooldownSeconds = 8,
            int slowWindows = 2, int fastWindows = 6, int minimumSamples = 30)
        {
            if (targetFps <= 0 || double.IsNaN(targetFps) || double.IsInfinity(targetFps) ||
                cooldownSeconds < 0 || double.IsNaN(cooldownSeconds) || double.IsInfinity(cooldownSeconds) ||
                slowWindows < 1 || fastWindows < 1 || minimumSamples < 1) throw new ArgumentOutOfRangeException();
            targetMs = 1000.0 / targetFps;
            this.cooldownSeconds = cooldownSeconds; this.slowWindows = slowWindows;
            this.fastWindows = fastWindows; this.minimumSamples = minimumSamples;
        }
        public bool Observe(FrameWindow window, double now)
        {
            if (double.IsNaN(now) || double.IsInfinity(now) || now < lastObservation) return false;
            lastObservation = now;
            if (window.Count < minimumSamples || window.MeanMs <= 0 || window.P95Ms <= 0 ||
                double.IsNaN(window.MeanMs) || double.IsNaN(window.P95Ms) ||
                double.IsInfinity(window.MeanMs) || double.IsInfinity(window.P95Ms))
            { ResetEvidence(); return false; }
            bool overloaded = window.MeanMs > targetMs * 1.12 && window.P95Ms > targetMs * 1.40;
            bool stable = window.MeanMs <= targetMs * 1.06 && window.P95Ms <= targetMs * 1.22;
            slow = overloaded ? Math.Min(slow + 1, slowWindows) : 0;
            fast = stable ? Math.Min(fast + 1, fastWindows) : 0;
            if (now - lastChange < cooldownSeconds) return false;
            if (slow >= slowWindows && Tier != PerformanceTier.Reduced)
                Tier = (PerformanceTier)((int)Tier + 1);
            else if (fast >= fastWindows && Tier != PerformanceTier.Full)
                Tier = (PerformanceTier)((int)Tier - 1);
            else return false;
            lastChange = now; ResetEvidence(); return true;
        }
        public void ResetEvidence() { slow = fast = 0; }
        public void Reset() { Tier = PerformanceTier.Full; lastChange = lastObservation = double.NegativeInfinity; ResetEvidence(); }
    }

    // Call from cosmetic animation/mesh refresh only, never from movement, collision, traffic logic,
    // races, police decisions, the player or a lift. Positions and gameplay remain frame-accurate.
    public static class VisualCadence
    {
        public static double IntervalSeconds(double squaredDistance, PerformanceTier tier)
        {
            if (squaredDistance < 0 || double.IsNaN(squaredDistance)) return 0;
            if (squaredDistance <= 25 * 25) return 0;  // near: every frame
            if (squaredDistance <= 80 * 80) return tier == PerformanceTier.Full ? 1.0 / 30 : tier == PerformanceTier.Balanced ? 1.0 / 20 : 1.0 / 15;
            if (squaredDistance <= 180 * 180) return tier == PerformanceTier.Full ? 1.0 / 15 : tier == PerformanceTier.Balanced ? .10 : .15;
            return tier == PerformanceTier.Full ? .20 : tier == PerformanceTier.Balanced ? .30 : .45;
        }
        // Initialize nextDue to -1. Stable ID spreads initial work across time; no catch-up bursts.
        public static bool Due(ref double nextDue, double now, double intervalSeconds, int stableId)
        {
            if (intervalSeconds <= 0) { nextDue = -1; return true; }
            if (double.IsNaN(now) || double.IsInfinity(now) || double.IsNaN(intervalSeconds) || double.IsInfinity(intervalSeconds)) return false;
            if (nextDue < 0 || double.IsNaN(nextDue) || double.IsInfinity(nextDue)) {
                uint h = unchecked((uint)stableId * 2654435761u);
                nextDue = now + (h / 4294967296.0) * intervalSeconds;
            }
            // Enforce a newly shorter interval if a moving entity gets closer / quality recovers.
            if (nextDue - now > intervalSeconds) nextDue = now + intervalSeconds;
            if (now < nextDue) return false;
            nextDue = now + intervalSeconds;
            return true;
        }
    }
}

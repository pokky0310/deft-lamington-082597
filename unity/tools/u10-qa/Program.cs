using System;
using World159.Performance;

static class Program
{
    static void Require(bool ok, string name)
    { if (!ok) throw new Exception("FAIL: " + name); Console.WriteLine("PASS " + name); }
    static bool Close(double a, double b) => Math.Abs(a - b) < 1e-8;
    static FrameWindow Window(double mean, double p95, int count = 120)
        => new FrameWindow(count, mean, p95, p95);
    static (int total, int peak) CadenceTest(PerformanceTier tier)
    {
        // 100 near, 200 medium, 250 far, 250 very far. Synthetic cosmetic refreshes only.
        const int count = 800, frames = 600;
        var due = new double[count];
        Array.Fill(due, -1);
        int total = 0, peak = 0;
        for (int frame = 0; frame < frames; frame++)
        {
            int work = 0;
            for (int i = 0; i < count; i++)
            {
                double distance = i < 100 ? 10 : i < 300 ? 60 : i < 550 ? 120 : 240;
                double interval = VisualCadence.IntervalSeconds(distance * distance, tier);
                if (VisualCadence.Due(ref due[i], frame / 60.0, interval, i)) work++;
            }
            total += work;
            peak = Math.Max(peak, work);
        }
        return (total, peak);
    }

    public static void Main()
    {
        var f = new FrameWindowBuffer(4);
        f.Add(10); f.Add(20); f.Add(30); f.Add(40);
        var first = f.Snapshot();
        Require(first.Count == 4 && Close(first.MeanMs, 25) && Close(first.P95Ms, 40) && Close(first.WorstMs, 40), "ring statistics / nearest-rank p95");
        f.Add(50); f.Add(-1); f.Add(double.NaN); f.Add(double.PositiveInfinity);
        var wrapped = f.Snapshot();
        Require(wrapped.Count == 4 && Close(wrapped.MeanMs, 35) && Close(wrapped.Fps, 1000.0 / 35), "ring wrap and invalid input");
        f.Clear();
        Require(f.Count == 0 && f.Snapshot().Fps == 0, "clean window reset");
        var p = new AdaptiveFrameBudget();
        Require(!p.Observe(Window(33, 38, 10), 0), "insufficient samples ignored");
        Require(!p.Observe(Window(33, 38), 2) && p.Tier == PerformanceTier.Full, "one slow window cannot degrade");
        Require(p.Observe(Window(33, 38), 4) && p.Tier == PerformanceTier.Balanced, "sustained pressure reduces tier");
        Require(!p.Observe(Window(33, 38), 6) && !p.Observe(Window(33, 38), 8) && !p.Observe(Window(33, 38), 10), "8-second cooldown");
        Require(p.Observe(Window(33, 38), 12) && p.Tier == PerformanceTier.Reduced, "second tier only after cooldown");
        for (int i = 1; i <= 5; i++) Require(!p.Observe(Window(16.67, 18), 12 + 2 * i), "stable recovery wait " + i);
        Require(p.Observe(Window(16.67, 18), 24) && p.Tier == PerformanceTier.Balanced, "six stable windows recover one tier");
        Require(!p.Observe(Window(16.67, 18), 22), "backward time ignored");
        for (int i = 1; i <= 5; i++) Require(!p.Observe(Window(16.67, 18), 24 + 2 * i), "second recovery wait " + i);
        Require(p.Observe(Window(16.67, 18), 36) && p.Tier == PerformanceTier.Full, "full recovery");
        p.Observe(Window(40, 44), 38); p.ResetEvidence();
        Require(!p.Observe(Window(40, 44), 40), "phase/pause reset does not carry pressure");
        p.Reset();
        Require(p.Tier == PerformanceTier.Full && !p.Observe(Window(40, 44), 2), "new session reset");
        double near = -1;
        Require(VisualCadence.Due(ref near, 0, 0, 5) && VisualCadence.Due(ref near, .016, 0, 5), "near refresh every frame");
        var next = -1.0;
        Require(VisualCadence.Due(ref next, 0, .2, 0), "stable zero ID initial phase");
        Require(!VisualCadence.Due(ref next, .1, .2, 0) && VisualCadence.Due(ref next, 20, .2, 0) && !VisualCadence.Due(ref next, 20.001, .2, 0), "no catch-up burst after time jump");
        Require(VisualCadence.IntervalSeconds(10 * 10, PerformanceTier.Reduced) == 0, "near visual quality maintained");
        var full = CadenceTest(PerformanceTier.Full);
        var balanced = CadenceTest(PerformanceTier.Balanced);
        var reduced = CadenceTest(PerformanceTier.Reduced);
        Require(full.total < 480000 && balanced.total < full.total && reduced.total < balanced.total, "cadence reduces synthetic cosmetic work");
        Require(full.peak < 800 && balanced.peak < 800 && reduced.peak < 800, "initial refreshes staggered");
        Console.WriteLine($"SYNTHETIC_VISUAL_REFRESHES baseline=480000 full={full.total} balanced={balanced.total} reduced={reduced.total} peaks={full.peak}/{balanced.peak}/{reduced.peak}");
        Console.WriteLine("U10_CORE_QA_PASS (data/policy only; not Unity runtime, FPS or rendering)");
    }
}

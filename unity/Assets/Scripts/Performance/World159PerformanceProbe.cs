using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Profiling;

namespace World159.Performance
{
    // Additive, monitor-only by default. No game asset or gameplay script dependency.
    [DisallowMultipleComponent]
    public sealed class World159PerformanceProbe : MonoBehaviour
    {
        public static World159PerformanceProbe Instance { get; private set; }
        static double playableAt = -1;
        public static bool IsPlayable => playableAt >= 0;
        public static double PlayableAt => playableAt;
        public static PerformanceTier CurrentTier => Instance == null || !Instance.adaptation ? PerformanceTier.Full : Instance.budget.Tier;
        public static PerformanceTier RecommendedTier => Instance == null ? PerformanceTier.Full : Instance.budget.Tier;
        const double WindowSeconds = 2.0;
        const int ReportWindowLimit = 180;
        readonly FrameWindowBuffer frames = new FrameWindowBuffer(480);
        readonly AdaptiveFrameBudget budget = new AdaptiveFrameBudget(60);
        readonly List<WindowRecord> records = new List<WindowRecord>(ReportWindowLimit);
        bool adaptation, paused, baselineRecorded, scaleEnabled, cameraScaleOriginal;
        float initialLodBias, initialShadowDistance, initialWidthScale, initialHeightScale;
        Camera scaledCamera;
        double nextWindow, windowStart, sessionReady = -1;
        string sceneLabel = "startup";
        int droppedWindows;

        [Serializable] public sealed class WindowRecord
        {
            public string phase, recommendedTier, appliedTier;
            public int frames;
            public double elapsedSeconds, meanMs, p95Ms, worstMs, fps;
            public long allocatedBytes, reservedBytes;
            public float widthScale, heightScale;
        }
        [Serializable] public sealed class SessionReport
        {
            public string schema = "world159-u10-perf-v1", utc, unityVersion, platform, device, graphics;
            public bool gameplayReadyMarked, adaptiveEnabled;
            public double unityStartupToPlayableSeconds;
            public int width, height, graphicsMemoryMB, systemMemoryMB, targetFrameRate, vSyncCount, discardedOldWindows;
            public WindowRecord[] windows;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatic() { Instance = null; playableAt = -1; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install()
        {
            if (Instance != null) return;
            new GameObject("WORLD159 U10 Performance Probe").AddComponent<World159PerformanceProbe>();
        }

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(this); return; }
            Instance = this;
            DontDestroyOnLoad(gameObject);
            RestartWindow(Time.realtimeSinceStartupAsDouble);
        }

        // Call once only when spawn, controls and collision have become usable (not scene loaded).
        // Startup time comes from Unity's runtime clock, not an OS launch timestamp.
        public static void MarkPlayable()
        {
            if (playableAt >= 0) return;
            playableAt = Time.realtimeSinceStartupAsDouble;
            if (Instance != null) Instance.BeginPlayable(playableAt);
        }
        void BeginPlayable(double now)
        {
            sessionReady = now;
            sceneLabel = "playable";
            budget.ResetEvidence();
            RestartWindow(now);
        }

        // Set from the current activity; labels only, no scene transition or data mutation.
        public static void MarkPhase(string label)
        {
            if (Instance == null || string.IsNullOrWhiteSpace(label)) return;
            Instance.sceneLabel = label.Length <= 80 ? label : label.Substring(0, 80);
            Instance.budget.ResetEvidence();
            Instance.RestartWindow(Time.realtimeSinceStartupAsDouble);
        }

        // Explicit opt-in after game integration; do not change project settings automatically.
        // Dynamic resolution additionally requires an explicitly supplied, compatible camera.
        // Do not use it if another system already controls dynamic resolution or quality settings.
        public void ConfigureAdaptive(bool enabled, Camera compatibleCamera = null)
        {
            RestoreQuality();
            adaptation = enabled;
            budget.Reset();
            if (enabled)
            {
                initialLodBias = QualitySettings.lodBias;
                initialShadowDistance = QualitySettings.shadowDistance;
                initialWidthScale = ScalableBufferManager.widthScaleFactor;
                initialHeightScale = ScalableBufferManager.heightScaleFactor;
                baselineRecorded = true;
                scaledCamera = compatibleCamera;
                if (scaledCamera != null) {
                    cameraScaleOriginal = scaledCamera.allowDynamicResolution;
                    scaledCamera.allowDynamicResolution = true;
                    scaleEnabled = true;
                }
            }
            RestartWindow(Time.realtimeSinceStartupAsDouble);
        }
        void ApplyQuality()
        {
            if (!adaptation || !baselineRecorded) return;
            float shadow = budget.Tier == PerformanceTier.Full ? 1f : budget.Tier == PerformanceTier.Balanced ? .75f : .5f;
            float lod = budget.Tier == PerformanceTier.Full ? 1f : budget.Tier == PerformanceTier.Balanced ? .85f : .7f;
            float scale = budget.Tier == PerformanceTier.Full ? 1f : budget.Tier == PerformanceTier.Balanced ? .90f : .80f;
            QualitySettings.shadowDistance = initialShadowDistance * shadow;
            QualitySettings.lodBias = initialLodBias * lod;
            if (scaleEnabled && scaledCamera != null) ScalableBufferManager.ResizeBuffers(initialWidthScale * scale, initialHeightScale * scale);
        }
        void RestoreQuality()
        {
            if (!baselineRecorded) return;
            QualitySettings.shadowDistance = initialShadowDistance;
            QualitySettings.lodBias = initialLodBias;
            if (scaleEnabled) {
                if (scaledCamera != null) scaledCamera.allowDynamicResolution = cameraScaleOriginal;
                ScalableBufferManager.ResizeBuffers(initialWidthScale, initialHeightScale);
            }
            baselineRecorded = scaleEnabled = false;
            scaledCamera = null;
        }
        void RestartWindow(double now) { frames.Clear(); windowStart = now; nextWindow = now + WindowSeconds; }
        void Update()
        {
            if (paused) return;
            double now = Time.realtimeSinceStartupAsDouble;
            if (playableAt >= 0 && sessionReady < 0) BeginPlayable(playableAt);
            frames.Add(Time.unscaledDeltaTime * 1000.0);
            if (now < nextWindow) return;
            FrameWindow stats = frames.Snapshot();
            if (stats.Count > 0) {
                // Only after a clean two-second window and five seconds of playable warm-up.
                bool ready = playableAt >= 0 && windowStart >= playableAt + 5;
                PerformanceTier appliedDuringWindow = adaptation ? budget.Tier : PerformanceTier.Full;
                if (records.Count == ReportWindowLimit) { records.RemoveAt(0); droppedWindows++; }
                var row = new WindowRecord {
                    phase = sceneLabel, elapsedSeconds = now, frames = stats.Count, meanMs = stats.MeanMs,
                    p95Ms = stats.P95Ms, worstMs = stats.WorstMs, fps = stats.Fps,
                    allocatedBytes = Profiler.GetTotalAllocatedMemoryLong(), reservedBytes = Profiler.GetTotalReservedMemoryLong(),
                    appliedTier = adaptation ? appliedDuringWindow.ToString() : "monitor-only",
                    widthScale = ScalableBufferManager.widthScaleFactor, heightScale = ScalableBufferManager.heightScaleFactor
                };
                if (ready && budget.Observe(stats, now)) ApplyQuality();
                row.recommendedTier = budget.Tier.ToString();
                records.Add(row);
            }
            RestartWindow(now);
        }
        void OnApplicationPause(bool isPaused)
        {
            paused = isPaused;
            budget.ResetEvidence();
            RestartWindow(Time.realtimeSinceStartupAsDouble);
            if (isPaused) SaveReport();
        }
        void OnApplicationQuit() { SaveReport(); }
        void OnDestroy() { if (Instance == this) { RestoreQuality(); Instance = null; } }

        public string SaveReport()
        {
            try {
                var report = new SessionReport {
                    utc = DateTime.UtcNow.ToString("o"), unityVersion = Application.unityVersion,
                    platform = Application.platform.ToString(), device = SystemInfo.deviceModel,
                    graphics = SystemInfo.graphicsDeviceName, gameplayReadyMarked = IsPlayable,
                    unityStartupToPlayableSeconds = IsPlayable ? playableAt : -1,
                    width = Screen.width, height = Screen.height, graphicsMemoryMB = SystemInfo.graphicsMemorySize,
                    systemMemoryMB = SystemInfo.systemMemorySize, targetFrameRate = Application.targetFrameRate,
                    vSyncCount = QualitySettings.vSyncCount, adaptiveEnabled = adaptation,
                    discardedOldWindows = droppedWindows, windows = records.ToArray()
                };
                string path = Path.Combine(Application.persistentDataPath, "world159_u10_perf.json");
                string temp = path + ".tmp";
                File.WriteAllText(temp, JsonUtility.ToJson(report, true));
                File.Copy(temp, path, true);
                File.Delete(temp);
                return path;
            } catch (Exception e) { Debug.LogWarning("WORLD159 U10 report could not be saved: " + e.Message); return null; }
        }
    }
}

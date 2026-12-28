using System;
using System.Collections.Generic;
using UnityEngine;

namespace World159 {
    // One lookup table per imported subtree, not a per-mesh Update component.
    // UUIDs are the original capture's stable references; dynamic behavior is ported separately.
    public sealed class World159SourceBindings : MonoBehaviour {
        [Serializable] public sealed class Entry {
            public string uuid, nativeName, originalName;
            public Transform node;
            public bool visible, castShadow, receiveShadow, sourceDrawDisabled;
            public int layers;
            public float renderOrder;
            public Vector3 expectedPositionMirrorZ;
        }
        public string sourceRoot;
        public Entry[] entries;
        [NonSerialized] Dictionary<string, Transform> index;
        public bool TryGetSourceTransform(string uuid,out Transform node) {
            if(index==null) {
                index=new Dictionary<string,Transform>(StringComparer.Ordinal);
                if(entries!=null) foreach(var e in entries) if(e.node!=null) index.Add(e.uuid,e.node);
            }
            return index.TryGetValue(uuid,out node);
        }
    }
}

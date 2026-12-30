using System;
using System.IO;
using System.Collections.Generic;
using System.Security.Cryptography;
using UnityEditor;
using UnityEngine;
using World159.U11;
using Object=UnityEngine.Object;
namespace World159.Editor {
    // Source pose validation plus optional independent U19 garage preview. Driving and public web stay unchanged.
    public static class World159U11ModeValidation {
        const string Folder="Assets/Models/World159/U11/ModeFleet";
        const string PreviewFolder="Assets/Resources/World159/U19/ModeFleet";
        [Serializable] sealed class Row {public string id,glbSha,bindingSha,rigSha;public int nodes,frames,modes;}
        [Serializable] sealed class TextureRow {public string file,sha256;}
        [Serializable] sealed class Catalog {public string schema,sourceSha;public Row[] cars;public TextureRow[] sharedTextures;}
        [Serializable] sealed class Result {public string id,limitation,error;public int verifiedFrames;public bool sourcePosePass,completeVisualCoverage,previewStaged;}
        [Serializable] sealed class Report {public string unityVersion,scope;public bool allSourcePoseSamplesPassed,allVisualCoverage,playModeVerified,deviceVerified;public int stagedPreviews;public Result[] cars;}
        static void Verify(string path,string expected){
            if(!File.Exists(path))throw new FileNotFoundException("Source mode asset missing",path);
            using(var h=SHA256.Create())using(var f=File.OpenRead(path)){
                string actual=BitConverter.ToString(h.ComputeHash(f)).Replace("-","").ToLowerInvariant();
                if(actual!=expected)throw new InvalidDataException("Source mode hash mismatch "+path);
            }
        }
        [MenuItem("WORLD159/U11/Validate all original mode pose samples")]
        public static void ValidateAll(){Validate(false);}
        [MenuItem("WORLD159/U19/Stage source-validated garage mode previews")]
        public static void StagePreviews(){Validate(true);}
        static void EnsureFolder(string path){
            if(AssetDatabase.IsValidFolder(path))return;
            string parent=Path.GetDirectoryName(path).Replace('\\','/');
            EnsureFolder(parent);AssetDatabase.CreateFolder(parent,Path.GetFileName(path));
        }
        static void StagePreview(Row row,GameObject asset,TextAsset source){
            EnsureFolder(PreviewFolder);
            string dest=PreviewFolder+"/"+row.id+".prefab";
            var previous=AssetDatabase.LoadAssetAtPath<GameObject>(dest);
            if(previous){
                var old=previous.GetComponent<World159U11ModeRig>();
                var b=previous.GetComponent<World159SourceBindings>();
                if(!old||old.sourceRig!=source||!b||b.entries.Length!=row.nodes)throw new InvalidDataException("Existing preview asset differs: "+dest);
                // Validate the existing runtime prefab itself, rather than trusting just the source binding.
                VerifyPreview(previous,row);
                return;
            }
            // Use a fresh copy: the validation instance has already had its original local poses changed.
            var instance=Object.Instantiate(asset);
            try{
                var rig=instance.AddComponent<World159U11ModeRig>();rig.sourceRig=source;
                if(!PrefabUtility.SaveAsPrefabAsset(instance,dest))throw new IOException("Could not save preview "+dest);
            }finally{Object.DestroyImmediate(instance);}
            var saved=AssetDatabase.LoadAssetAtPath<GameObject>(dest);
            if(!saved)throw new IOException("Preview reload failed "+dest);
            VerifyPreview(saved,row);
        }
        static void VerifyPreview(GameObject asset,Row row){
            var copy=Object.Instantiate(asset);
            try{
                var check=copy.GetComponent<World159U11ModeRig>();check.Initialize();
                if(check.VehicleId!=row.id)throw new InvalidDataException("Preview identity mismatch");
                int frames=0,tracks=0;
                foreach(string mode in check.TrackNames){tracks++;for(int k=0;k<check.FrameCount(mode);k++){check.VerifySample(mode,k);frames++;}}
                if(frames!=row.frames||tracks!=row.modes)throw new InvalidDataException("Preview frame coverage differs");
            }finally{Object.DestroyImmediate(copy);}
        }
        static void Validate(bool stage){
            var catalog=JsonUtility.FromJson<Catalog>(File.ReadAllText(Folder+"/catalog.json"));
            if(catalog==null||catalog.schema!="W159_U11_MODE_UNION_1"||catalog.sourceSha!="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"||catalog.cars==null||catalog.cars.Length!=27||catalog.sharedTextures==null||catalog.sharedTextures.Length==0)throw new InvalidDataException("Invalid source mode fleet index");
            foreach(var t in catalog.sharedTextures)Verify(Folder+"/"+t.file,t.sha256);
            var results=new List<Result>();bool pass=true,coverage=true;int total=0,staged=0;
            foreach(var row in catalog.cars){
                var r=new Result{id=row.id};results.Add(r);GameObject instance=null;
                try{
                    string path=Folder+"/"+row.id+".glb",binding=Folder+"/"+row.id+".binding.json",rigPath=Folder+"/"+row.id+".rig.bytes";
                    Verify(path,row.glbSha);Verify(binding,row.bindingSha);Verify(rigPath,row.rigSha);
                    AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);AssetDatabase.ImportAsset(rigPath,ImportAssetOptions.ForceSynchronousImport);
                    string prefab=Folder+"/"+row.id+".native.prefab";
                    if(!AssetDatabase.LoadAssetAtPath<GameObject>(prefab))World159CapturedSubtreeEditor.CreatePrefab(path);
                    var asset=AssetDatabase.LoadAssetAtPath<GameObject>(prefab);var source=AssetDatabase.LoadAssetAtPath<TextAsset>(rigPath);
                    if(!asset||!source)throw new InvalidDataException("Source mode Unity import failed "+row.id);
                    instance=Object.Instantiate(asset);instance.name="U11 isolated pose QA "+row.id;
                    var p=instance.AddComponent<World159U11ModeRig>();p.sourceRig=source;p.Initialize();
                    if(!p.PreviewReady||p.VehicleId!=row.id||instance.GetComponent<World159SourceBindings>().entries.Length!=row.nodes)throw new InvalidDataException("Source mode identity failed");
                    int tracks=0;
                    foreach(string mode in p.TrackNames){tracks++;for(int k=0;k<p.FrameCount(mode);k++){p.VerifySample(mode,k);r.verifiedFrames++;}}
                    if(tracks!=row.modes||r.verifiedFrames!=row.frames)throw new InvalidDataException("Source mode sample coverage mismatch");
                    r.sourcePosePass=true;r.completeVisualCoverage=p.CompleteVisualCoverage;r.limitation=p.Limitation;total+=r.verifiedFrames;
                    coverage&=r.completeVisualCoverage;
                    if(stage){StagePreview(row,asset,source);r.previewStaged=true;staged++;}
                }catch(Exception e){r.error=e.ToString();pass=false;coverage=false;if(stage)Debug.LogWarning("U19 preview excluded "+row.id+": "+e);else Debug.LogError("U11 source rig "+row.id+": "+e);}
                finally{
                    if(instance)Object.DestroyImmediate(instance);
                    // Do not leave an invalid resource available to a native player.
                    if(stage&&!r.previewStaged){string dest=PreviewFolder+"/"+row.id+".prefab";if(AssetDatabase.LoadAssetAtPath<GameObject>(dest))AssetDatabase.DeleteAsset(dest);}
                }
            }
            var report=new Report{unityVersion=Application.unityVersion,scope="Unity Editor import, exact source sample local matrix and visibility only; no Play Mode, interpolation parity, physics, rendering, or device validation",allSourcePoseSamplesPassed=pass,allVisualCoverage=coverage,stagedPreviews=staged,playModeVerified=false,deviceVerified=false,cars=results.ToArray()};
            Directory.CreateDirectory("qa");File.WriteAllText(stage?"qa/u19-preview-editor-result.json":"qa/u11-unity-editor-result.json",JsonUtility.ToJson(report,true));
            AssetDatabase.SaveAssets();
            if(!pass&&!stage)throw new InvalidDataException("U11 source pose validation did not pass. See qa/u11-unity-editor-result.json");
            if(stage)Debug.Log("U19_STAGED_PREVIEWS "+staged+"/27; failed cars excluded; source pose coverage only.");
            Debug.Log("U11_EDITOR_POSE_PASS "+total+" source samples; full visual coverage "+coverage+"; Play Mode/device not verified.");
        }
    }
}

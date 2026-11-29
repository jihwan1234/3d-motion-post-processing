// Put in Assets/Editor. Renders the provided / enhanced CSV on the rigged character
// with the course's own retargeting (BlazeDataExtraction.UpdateBlazePose).
// Unity -batchmode -quit -projectPath <proj> -executeMethod BlazeBatchRender.Run -csvDir <dir> -outDir <dir>
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class BlazeBatchRender
{
    static string Arg(string k) { var a = Environment.GetCommandLineArgs(); return a[Array.IndexOf(a, k) + 1]; }

    public static void Run()
    {
        foreach (var name in new[] { "provided", "enhanced" })
        {
            // reopen the scene so that every run starts from the T-pose
            EditorSceneManager.OpenScene("Assets/Scenes/BlazePose.unity");
            var bde = UnityEngine.Object.FindFirstObjectByType<BlazeDataExtraction>();
            foreach (var n in new[] { "joint_root", "blaze_pose_actor", "Capsules" })
                GameObject.Find(n)?.SetActive(false);

            var skel = ScriptableObject.CreateInstance<BlazePoseSkeletonBuilder>();
            skel.BuildHumanoidMapping(bde.Character, bde.Character.GetComponentInChildren<Animator>());

            var data = ScriptableObject.CreateInstance<BlazePoseDataFile>();
            typeof(BlazePoseDataFile).GetField("csvFileNameList", BindingFlags.NonPublic | BindingFlags.Instance)
                .SetValue(data, new List<string> { Path.Combine(Arg("-csvDir"), name + ".csv") });
            data.ImportCSVData(0, 1f);

            // batch mode renders many poses per editor tick: force re-skinning every render
            foreach (var r in bde.Character.GetComponentsInChildren<SkinnedMeshRenderer>())
            { r.forceMatrixRecalculationPerRender = true; r.updateWhenOffscreen = true; }
            bde.Character.DrawSkeleton = false;

            var cam = Camera.main;
            cam.transform.position = new Vector3(0, 4.2f, 14.5f);
            cam.transform.LookAt(new Vector3(0, 3.7f, 0));
            cam.fieldOfView = 36; cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(.93f, .95f, .97f);
            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.transform.localScale = Vector3.one * 3;
            var rt = new RenderTexture(480, 480, 24) { antiAliasing = 4 };
            cam.targetTexture = rt; RenderTexture.active = rt;
            var tex = new Texture2D(480, 480, TextureFormat.RGB24, false);

            for (int f = 0; f < data.frameDict.Count; f++)
            {
                bde.UpdateBlazePose(skel, data.frameDict[f].ToArray());
                cam.Render();
                tex.ReadPixels(new Rect(0, 0, 480, 480), 0, 0); tex.Apply();
                File.WriteAllBytes(Path.Combine(Arg("-outDir"), $"{name}_{f:0000}.jpg"), tex.EncodeToJPG(88));
            }
            Debug.Log($"RENDERED {name} {data.frameDict.Count}");
        }
    }
}

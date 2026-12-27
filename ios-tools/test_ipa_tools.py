import hashlib, json, pathlib, plistlib, tempfile, unittest, zipfile, sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from ipa_tools import safe_extract, read_request, verify_hash, inspect_ipa

class PipelineTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory(); self.p=pathlib.Path(self.temp.name)
 def tearDown(self):self.temp.cleanup()
 def test_xcode_export(self):
  archive=self.p/"export.zip"
  with zipfile.ZipFile(archive,"w") as z:z.writestr("Unity-iPhone.xcodeproj/project.pbxproj","{}")
  verify_hash(archive,hashlib.sha256(archive.read_bytes()).hexdigest())
  self.assertEqual(safe_extract(archive,self.p/"extracted"),(self.p/"extracted").resolve())
 def test_invalid_export(self):
  for i,path in enumerate(("../bad","/absolute","C:/bad","bad\\file")):
   archive=self.p/f"bad{i}.zip"
   with zipfile.ZipFile(archive,"w") as z:z.writestr(path,"bad")
   with self.assertRaises(ValueError):safe_extract(archive,self.p/f"extract{i}")
  self.assertFalse((self.p/"bad").exists())
 def test_hash_mismatch(self):
  p=self.p/"test";p.write_text("hello")
  with self.assertRaises(ValueError):verify_hash(p,"0"*64)
 def test_request_validation(self):
  p=self.p/"request.json"
  p.write_text(json.dumps({"format":1,"release_tag":"world159-ios-export-20261228-010203-1234abcd","sha256":"a"*64}))
  self.assertEqual(read_request(p)["sha256"],"a"*64)
  p.write_text(json.dumps({"format":1,"release_tag":"bad; echo","sha256":"a"*64}))
  with self.assertRaises(ValueError):read_request(p)
 def test_ipa_structure(self):
  p=self.p/"test.ipa"; root="Payload/WORLD159.app/"
  plist={"CFBundleExecutable":"WORLD159","CFBundleIdentifier":"org.transformingworld.world159","CFBundleSupportedPlatforms":["iPhoneOS"]}
  with zipfile.ZipFile(p,"w") as z:
   z.writestr(root+"Info.plist",plistlib.dumps(plist));z.writestr(root+"WORLD159",b"fixture")
   z.writestr(root+"Frameworks/UnityFramework.framework/UnityFramework",b"fixture")
  self.assertTrue(inspect_ipa(p,True)["unity_framework"])
  p2=self.p/"invalid.ipa"
  with zipfile.ZipFile(p2,"w") as z:
   z.writestr(root+"Info.plist",plistlib.dumps(plist));z.writestr(root+"WORLD159",b"fixture")
  with self.assertRaises(ValueError):inspect_ipa(p2,True)
if __name__=="__main__":unittest.main(verbosity=2)

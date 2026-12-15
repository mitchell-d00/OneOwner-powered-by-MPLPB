import hashlib,importlib.util,json,tempfile,unittest,zipfile
from pathlib import Path
spec=importlib.util.spec_from_file_location('product_site',Path(__file__).parents[1]/'scripts/verify_product_site.py');site=importlib.util.module_from_spec(spec);spec.loader.exec_module(site)
class SiteArtifactTests(unittest.TestCase):
 def fixture(self,root,pin='a'*40):
  html=b'<html>tested application</html>';files={'OneOwner.html':html,'ONEOWNER-API.json':json.dumps({'upstream':{'commit':pin}}).encode(),'ONEOWNER-LLMS.txt':b'page-local API guide'}
  manifest={'upstream_commit':pin,'standalone_sha256':hashlib.sha256(html).hexdigest(),'files':{n:hashlib.sha256(b).hexdigest() for n,b in files.items()}}
  archive=root/'product.zip'
  with zipfile.ZipFile(archive,'w') as z:
   for n,b in files.items():z.writestr(n,b)
   z.writestr('ONEOWNER-MANIFEST.json',json.dumps(manifest))
  (root/'app.html').write_bytes(html);return archive
 def test_exact_tested_html_and_metadata_publish_together(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);archive=self.fixture(root);result=site.verified_site(archive,root/'app.html',root/'site','a'*40)
   self.assertEqual(result['engine'],'a'*40);self.assertEqual((root/'site/index.html').read_bytes(),(root/'app.html').read_bytes());self.assertTrue((root/'site/.well-known/oneowner.json').exists())
 def test_mixed_html_and_wrong_reviewed_engine_cannot_publish(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);archive=self.fixture(root)
   with self.assertRaises(ValueError):site.verified_site(archive,root/'app.html',root/'site','b'*40)
   (root/'app.html').write_bytes(b'new untested source')
   with self.assertRaises(ValueError):site.verified_site(archive,root/'app.html',root/'site','a'*40)
   self.assertFalse((root/'site').exists())
 def test_replaced_discovery_is_not_trusted_even_with_plausible_pin(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);archive=self.fixture(root)
   with zipfile.ZipFile(archive) as z:items={n:z.read(n) for n in z.namelist()}
   items['ONEOWNER-API.json']=b'{"upstream":{"commit":"a"},"unexpected":"other revision"}'
   with zipfile.ZipFile(archive,'w') as z:
    for n,b in items.items():z.writestr(n,b)
   with self.assertRaises(ValueError):site.verified_site(archive,root/'app.html',root/'site','a'*40)

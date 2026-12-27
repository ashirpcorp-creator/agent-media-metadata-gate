import unittest
from inspect_color_tags import compare
BASE={"width":64,"height":64,"sample_aspect_ratio":"1:1","pix_fmt":"yuv420p","color_range":"tv","color_space":"bt709","color_transfer":"bt709","color_primaries":"bt709"}
class Tests(unittest.TestCase):
    def test_exact(self): self.assertEqual(compare(BASE,BASE)["status"],"MATCH_SDR_METADATA_ONLY")
    def test_actual_pair(self):
        a={k:v for k,v in BASE.items() if k not in ("color_transfer","color_primaries")}
        b=dict(BASE,color_space="smpte170m",color_transfer="smpte170m",color_primaries="smpte170m")
        x=compare(a,b);self.assertEqual(x["status"],"HOLD");self.assertIn("color_space",x["different"]);self.assertIn("master.color_transfer",x["missing_or_invalid"])
    def test_both_missing(self):
        a=dict(BASE);del a["color_primaries"]
        self.assertEqual(compare(a,a)["status"],"HOLD")
    def test_range(self): self.assertEqual(compare(BASE,dict(BASE,color_range="pc"))["status"],"HOLD")
    def test_sar(self): self.assertEqual(compare(BASE,dict(BASE,sample_aspect_ratio="4:3"))["status"],"HOLD")
    def test_sar_equivalent(self): self.assertEqual(compare(BASE,dict(BASE,sample_aspect_ratio="2:2"))["status"],"MATCH_SDR_METADATA_ONLY")
    def test_pixel(self): self.assertEqual(compare(BASE,dict(BASE,pix_fmt="yuv420p10le"))["status"],"HOLD")
    def test_unknown(self): self.assertEqual(compare(BASE,dict(BASE,color_transfer="unknown"))["status"],"HOLD")
    def test_hdr(self):
        a=dict(BASE,color_transfer="smpte2084",color_space="bt2020nc",color_primaries="bt2020")
        self.assertEqual(compare(a,a)["status"],"HOLD")
    def test_bad_width(self): self.assertEqual(compare(BASE,dict(BASE,width=True))["status"],"HOLD")
    def test_arbitrary_tag(self):
        a=dict(BASE,color_space="made_up");self.assertEqual(compare(a,a)["status"],"HOLD")
    def test_bad_object(self): self.assertEqual(compare(None,BASE)["status"],"HOLD")
    def test_zero_sar(self): self.assertEqual(compare(BASE,dict(BASE,sample_aspect_ratio="0:1"))["status"],"HOLD")
if __name__=="__main__": unittest.main()

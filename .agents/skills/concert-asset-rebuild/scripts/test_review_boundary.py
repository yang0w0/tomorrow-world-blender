import unittest
from PIL import Image, ImageDraw
from review_boundary import compare, disk_expand, seam

def rect(coords, size=(20,20)):
    x=Image.new("L", size)
    ImageDraw.Draw(x).rectangle(coords, fill=255)
    return x

class BoundaryTests(unittest.TestCase):
    def test_seam_not_entire_silhouette(self):
        a,b=rect((3,3,7,12)),rect((8,3,14,12))
        self.assertEqual(seam(a,b,Image.new("L",a.size)).getbbox(),(7,3,8,13))

    def test_nonwrapping_euclidean_budget(self):
        m=disk_expand(rect((0,0,0,0)),1)
        self.assertEqual(m.getpixel((1,0)),255)
        self.assertEqual(m.getpixel((1,1)),0)
        self.assertEqual(m.getpixel((19,0)),0)

    def test_shifted_same_seam_needs_evidenced_tolerance(self):
        a,b=rect((3,3,7,12)),rect((8,3,14,12))
        c,d=rect((3,3,8,12)),rect((9,3,14,12))
        bg,ig=Image.new("RGB",a.size), Image.new("L",a.size)
        _,zero=compare(bg,a,b,c,d,ig,0)
        _,one=compare(bg,a,b,c,d,ig,1)
        self.assertEqual(zero["exact_overlap_px"],0)
        self.assertEqual(one["reference_seam_within_budget"],1)
        self.assertEqual(one["model_seam_within_budget"],1)

    def test_hidden_seam_cannot_pass(self):
        a,b=rect((3,3,7,12)),rect((8,3,14,12))
        with self.assertRaisesRegex(ValueError,"no visible"):
            compare(Image.new("RGB",a.size),a,b,a,b,rect((6,2,9,14)),1)

    def test_double_label_rejected(self):
        a,b=rect((3,3,7,12)),rect((7,3,14,12))
        with self.assertRaisesRegex(ValueError,"overlap"):
            seam(a,b,Image.new("L",a.size))

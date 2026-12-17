import unittest
from PIL import Image, ImageDraw
from review_images import coarse, count, overlay

class ReviewImagesTest(unittest.TestCase):
    def test_cyclic_hue_wrap_groups_bright_and_dark(self):
        im=Image.new('RGB',(7,1))
        im.putdata([(255,0,24),(206,52,58),(98,15,20),(255,17,0),(205,210,221),(9,1,3),(33,155,44)])
        _, groups, unknown=coarse(im,Image.new('L',im.size,255),{'A':{'hue':[[345,20]],'display':im.getpixel((0,0))}})
        self.assertEqual(list(groups['A'][0].tobytes()),[255,255,255,255,0,0,0])
        self.assertEqual(count(unknown),3)

    def test_overlapping_groups_are_not_assigned_by_order(self):
        im=Image.new('HSV',(2,1),(0,255,255)).convert('RGB')
        roi=Image.new('L',im.size); roi.putpixel((0,0),255)
        c={'x':{'hue':[[355,15]],'display':im.getpixel((0,0))},'y':{'hue':[[0,20]],'display':im.getpixel((1,0))}}
        _, groups, unknown=coarse(im,roi,c)
        self.assertEqual([n for _,n in groups.values()],[0,0])
        self.assertEqual(list(unknown.tobytes()),[255,0])

    def test_shift_changes_shape_overlap_and_center(self):
        im=Image.new('RGB',(20,20))
        a=Image.new('L',im.size); b=a.copy(); ignore=a.copy()
        ImageDraw.Draw(a).rectangle((4,4,9,11),fill=255)
        ImageDraw.Draw(b).rectangle((5,4,10,11),fill=255)
        _, r=overlay(im,a,b,ignore)
        self.assertAlmostEqual(r['visible_mask_iou'],5/7,places=5)
        self.assertEqual(r['model_center_offset_px'],[1,0])

    def test_ignore_hides_occluded_difference_and_false_edge(self):
        im=Image.new('RGB',(20,20))
        a=Image.new('L',im.size); b=a.copy(); ignore=a.copy()
        ImageDraw.Draw(a).rectangle((4,4,9,11),fill=255)
        ImageDraw.Draw(b).rectangle((4,4,10,11),fill=255)
        ImageDraw.Draw(ignore).rectangle((10,0,13,19),fill=255)
        result, r=overlay(im,a,b,ignore)
        self.assertEqual(r['visible_mask_iou'],1)
        self.assertEqual(result.getpixel((10,8)),result.getpixel((11,8)))

    def test_empty_foreground_fails(self):
        im=Image.new('RGB',(12,12))
        m=Image.new('L',im.size)
        with self.assertRaises(ValueError):
            overlay(im,m,m,m)

if __name__=='__main__':
    unittest.main()

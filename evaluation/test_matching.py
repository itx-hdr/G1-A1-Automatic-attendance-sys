import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
from matching_evaluation import summarize,resolve_duplicates,leave_one_image_out
from matching_evaluation import embedded
from matching_evaluation import candidates
from sg2_face_quality.geometry import TEMPLATE_112
from recognition_models import match_gallery


class MatchingTests(unittest.TestCase):
    def test_threshold_and_top_two_margin_keep_uncertain_unknown(self):
        features=np.eye(2,dtype=np.float32);labels=['A','B']
        self.assertEqual(match_gallery(np.array([1.,0.]),features,labels,threshold=.65)['name'],'A')
        self.assertIsNone(match_gallery(np.array([.7,.7]),features,labels,threshold=.65,margin=.08)['name'])
        self.assertIsNone(match_gallery(np.array([.4,.1]),features,labels,threshold=.65)['name'])

    def test_unknown_human_name_is_not_a_known_out_of_gallery_label(self):
        records=[{'face_id':'x','prediction':{'name':None}}]
        truth={'x':{'role':'evaluation','status':'unknown','name':''}}
        summary=summarize(records,truth,{'A'})
        self.assertEqual(summary['manually_scorable_evaluation_labels'],0)
        self.assertEqual(summary['correct_unknown_rejections'],0)

    def test_only_correct_named_matches_count_toward_naming_goal(self):
        records=[{'face_id':'a','prediction':{'name':'A'}},{'face_id':'b','prediction':{'name':None}},
                 {'face_id':'c','prediction':{'name':'A'}}]
        truth={k:{'role':'evaluation','status':'named','name':name} for k,name in [('a','A'),('b','B'),('c','C')]}
        summary=summarize(records,truth,{'A'})
        self.assertEqual(summary['correct_named_matches'],1)
        self.assertEqual(summary['correct_unknown_rejections'],1)
        self.assertEqual(summary['wrong_named_matches'],1)

    def test_duplicate_name_is_not_counted_on_two_faces_in_one_frame(self):
        records=[{'frame_id':0,'prediction':{'name':'A','score':.8}},
                 {'frame_id':0,'prediction':{'name':'A','score':.7}}]
        resolve_duplicates(records)
        self.assertEqual(records[0]['prediction']['name'],'A')
        self.assertIsNone(records[1]['prediction']['name'])

    def test_photo_probe_cannot_match_itself(self):
        result=leave_one_image_out([np.array([1.,0.]),np.array([0.,1.])],['A','B'],'multi_view_max',.8,.08)
        self.assertEqual(result['correct_names'],0)
        self.assertEqual(result['unknown'],2)

    def test_identical_pixels_share_base_feature_cache_across_preprocessing_labels(self):
        class Model:
            sha256='test-model';calls=0
            def embed(self,rgb):self.calls+=1;return np.array([1.,0.],np.float32)
        model=Model();rgb=np.full((112,112,3),100,np.uint8)
        with tempfile.TemporaryDirectory() as directory,patch('matching_evaluation.ROOT',Path(directory)):
            a=embedded(model,rgb,'similarity');b=embedded(model,rgb,'gamma')
            np.testing.assert_array_equal(a,b)
            self.assertEqual(model.calls,1)

    def test_diagnostic_small_face_alignment_does_not_override_quality_rejection(self):
        class Landmarker:
            def extract(self,*_):return TEMPLATE_112*.23+[20,20]
        class Processor:
            landmarker=Landmarker()
            def process_face(self,image,face,index,**kwargs):
                return {'landmarks':None,'accepted':False},None,image[20:48,20:48]
        image=np.random.default_rng(78).integers(40,200,(64,64,3),dtype=np.uint8)
        outputs,result=candidates(image,{'bbox':[20,20,28,28],'confidence':.9},Processor())
        self.assertIsNotNone(outputs['similarity'])
        self.assertIsNone(outputs['recovery'])
        self.assertFalse(result['accepted'])


if __name__=='__main__':unittest.main()

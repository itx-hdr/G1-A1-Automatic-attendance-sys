"""Real supplied student-photo regression tests; no retired portrait fixtures."""
from pathlib import Path
import unittest
import cv2
import numpy as np
from adapter import Detector
from run_evaluation import variant
from sg2_face_quality.quality import QualityProcessor

ROOT=Path(__file__).resolve().parents[1]


class StudentPhotoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=cv2.imread(str(ROOT/'datasets/Database/AbdulRehman_Front.jpeg'))
        if cls.image is None:raise RuntimeError('Extract the supplied Database.zip first')
        cls.faces,_=Detector().detect(cls.image)
        if not cls.faces:raise RuntimeError('No face found in fixed regression photo')
        cls.processor=QualityProcessor()

    def test_real_supplied_face_and_quality_confidence_independence(self):
        face=self.faces[0]
        low,pair,_=self.processor.process_face(self.image,dict(face,confidence=.2),0)
        high,_,_=self.processor.process_face(self.image,dict(face,confidence=.99),0)
        self.assertTrue(low['accepted'],low['rejection_reasons'])
        self.assertEqual(len(low['landmarks']),5)
        self.assertIsNotNone(pair)
        self.assertEqual(low['quality'],high['quality'])
        self.assertEqual(pair[1].shape,(3,112,112))

    def test_supplied_face_severe_degradations_are_rejected(self):
        for kind,reason in [('blur','blur'),('dark','underexposed'),('bright','overexposed'),('small','too_small')]:
            with self.subTest(kind=kind):
                image,face=variant(self.image,self.faces[0],kind)
                before=image.copy()
                result,pair,_=self.processor.process_face(image,face,0)
                self.assertFalse(result['accepted'])
                self.assertIn(reason,result['rejection_reasons'])
                self.assertIsNone(pair)
                np.testing.assert_array_equal(image,before)


if __name__=='__main__':unittest.main(verbosity=2)

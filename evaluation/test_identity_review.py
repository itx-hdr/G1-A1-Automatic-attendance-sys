from pathlib import Path
import tempfile,unittest
from identity_review_server import LabelStore,validated_label


class IdentityReviewTests(unittest.TestCase):
    def setUp(self):
        self.task={'frames':[{'faces':[{'id':'dev-0','role':'development','frame_id':0,'face_index':0},
                                      {'id':'eval-1','role':'evaluation','frame_id':100,'face_index':1}]}]}
        self.face_map={face['id']:face for frame in self.task['frames'] for face in frame['faces']}

    def test_evaluation_labels_cannot_enroll(self):
        label=validated_label({'face_id':'eval-1','status':'named','name':'Test Person'},self.face_map)
        self.assertFalse(label['enrollment_allowed'])
        self.assertEqual(label['role'],'evaluation')

    def test_development_named_label_can_enroll_but_unknown_cannot(self):
        label=validated_label({'face_id':'dev-0','status':'named','name':' Test   Person '},self.face_map)
        self.assertTrue(label['enrollment_allowed']);self.assertEqual(label['name'],'Test Person')
        self.assertFalse(validated_label({'face_id':'dev-0','status':'unknown','name':''},self.face_map)['enrollment_allowed'])

    def test_invalid_ids_names_and_extra_role_fields_rejected(self):
        for value in ({'face_id':'../outside','status':'named','name':'Test'},
                      {'face_id':'dev-0','status':'named','name':''},
                      {'face_id':'dev-0','status':'unknown','name':'Test'},
                      {'face_id':'dev-0','status':'named','name':'Test\nPerson'},
                      {'face_id':'eval-1','status':'named','name':'Test','role':'development'}):
            with self.assertRaises(ValueError):validated_label(value,self.face_map)

    def test_atomic_persistence_and_edit_history(self):
        with tempfile.TemporaryDirectory() as folder:
            store=LabelStore(folder,self.task)
            store.save({'face_id':'dev-0','status':'named','name':'Test A'})
            store.save({'face_id':'dev-0','status':'named','name':'Test B'})
            restored=LabelStore(folder,self.task)
            self.assertEqual(restored.snapshot()['dev-0']['name'],'Test B')
            self.assertEqual(len((Path(folder)/'label_revisions.jsonl').read_text().splitlines()),2)


if __name__=='__main__':unittest.main()

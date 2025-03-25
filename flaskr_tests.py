import os
import app as athleats
import unittest
import tempfile

def main():
    assert True is True

'''
class AthleatsTestCase(unittest.TestCase):

    def setUp(self):
        self.db_fd, athleats.app.config['DATABASE'] = tempfile.mkstemp()
        athleats.app.testing = True
        self.app = athleats.app.test_client()
        with athleats.app.app_context():
            athleats.init_db()

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(flaskr.app.config['DATABASE'])
'''

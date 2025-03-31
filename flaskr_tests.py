import os
import app as athleats
import unittest
import tempfile


class AthleatsTestCase(unittest.TestCase):
    def setUp(self):
        # make temporary database for app to run on in tests
        self.db_fd, athleats.app.config['DATABASE'] = tempfile.mkstemp()

        # enter testing mode and make a "user of the app"
        athleats.app.testing = True
        self.app = athleats.app.test_client()

        # open a database with the schema
        with athleats.app.app_context():
            athleats.init_db()

    def tearDown(self):
        # close the temporary database and disconnect from it
        os.close(self.db_fd)
        os.unlink(athleats.app.config['DATABASE'])

    def test_homepage(self):
        rv= self.app.get('/')

        # verify that the data is on the correct page
        assert b'AthlEats' in rv.data

    def test_add_meal(self):
        rv = self.app.post('/added_meal', data=dict(
            h_cals = '600',
            h_fats = '30',
            h_carbs = '40',
            h_protein = '42'), follow_redirects = True)

        with self.app.session_transaction() as session:
            assert session['daily_cals'] == 600
            assert session['daily_fats'] == 30
            assert session['daily_carbs'] == 40
            assert session['daily_proteins'] == 42


def test_works(self):
        assert True == True

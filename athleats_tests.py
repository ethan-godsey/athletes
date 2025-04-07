import os
import app as athleats
import unittest
import tempfile

class AthleatsLoginTestCase(unittest.TestCase):
    '''Test cases for anything login based'''
    def setUp(self):
        # make temporary database for app to run on in tests
        self.db, athleats.app.config['DATABASE'] = tempfile.mkstemp()
        # enter testing mode and make a "user of the app"
        athleats.app.testing = True
        self.app = athleats.app.test_client()

        # open a database with the schema
        with athleats.app.app_context():
            athleats.init_db()

        fake_client = self.app.post('/register',
                                    data={'username': 'admin', 'password': '1234', 'email': 'admin@iwu.edu'})
        fake_survey = self.app.post('/survey',
                                    data={'height': 73, 'weight': 180, 'age': 20, 'activity': 4, 'gender': 'Male'})

    def tearDown(self):
        # close the temporary database and disconnect from it
        os.close(self.db)
        os.unlink(athleats.app.config['DATABASE'])

    def test_register(self):
        '''test the register method in app.py, which should lead to survey'''
        self.app.post('/register', data=dict(
            username="hello",
            password="hello",
            email="hello@gmail.com"
        ), follow_redirects = True)
        rv = self.app.get('/survey')
        assert b'Calculate Your BMR' in rv.data

    def test_login(self):
        '''test the login method in app.py, which should redirect to home'''
        self.app.post('/login', data=dict(
            username="admin",
            password="1234"
        ), follow_redirects = True)
        rv = self.app.get('/')
        assert b'Welcome' in rv.data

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

        fake_client = self.app.post('/register', data={ 'username': 'admin', 'password': '1234', 'email': 'admin@iwu.edu'})
        fake_survey = self.app.post('/survey', data={'height' : 73, 'weight' : 180, 'age' : 20, 'activity' : 4, 'gender' : 'Male' })

    def tearDown(self):
        # close the temporary database and disconnect from it
        os.close(self.db_fd)
        os.unlink(athleats.app.config['DATABASE'])

    def test_homepage(self):
        # similar to test login
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        rv = self.app.get('/')
        # verify that the data is on the correct page
        print(rv.data)
        assert b'Welcome' in rv.data

    def test_add_meal(self):

        self.app.post('/added_meal', data=dict(
            h_cals = '600',
            h_fats = '30',
            h_carbs = '40',
            h_protein = '42'), follow_redirects = True)

        rv = self.app.get('/progress')
        # print(rv.data)
        assert b'600' in rv.data
        assert b'30' in rv.data
        assert b'40' in rv.data
        assert b'42' in rv.data

    '''
    def test_survey(self):
        self.app.post()
    '''



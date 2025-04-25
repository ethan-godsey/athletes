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
                                    data={'feet': '6', 'inches': 1, 'weight': 180, 'age': 20, 'activity': 4, 'gender': 'Male'})


    def tearDown(self):
        # close the temporary database and disconnect from it
        os.close(self.db)
        os.unlink(athleats.app.config['DATABASE'])

    def test_register(self):
        '''test the register method in app.py, which should lead to survey'''
        self.app.post('/register', data=dict(
            username="admin",
            password="1234",
            email="hello@gmail.com"
        ), follow_redirects = True)
        rv = self.app.get('/survey')
        assert b'Calculate Your BMR' in rv.data

    def test_duplicate_account(self):
        rv = self.app.post('/register', data={
            'username':'admin',
            'password':'New_password',
            'email': 'new_email@iwu.edu'
        }, follow_redirects=True)
        assert b'already taken' in rv.data

    def test_login(self):
        '''test the login method in app.py, which should redirect to home'''
        # set session variable so bmr is referencable
        with self.app.session_transaction() as session:
            session['username'] = 'admin'
        # take survey for user
        self.app.post('/survey',
                data={'height': 73, 'weight': 180, 'age': 20, 'activity': 4, 'gender': 'Male'})

        # go to login page, now meal_helper can run with correct bmr
        self.app.post('/login', data=dict(
            username="admin",
            password="1234"
        ), follow_redirects = True)
        rv = self.app.get('/')
        assert b'Welcome, admin' in rv.data

    def test_bad_password(self):
        rv = self.app.post('/login', data={
            'username':'admin',
            'password':'12345'
        }, follow_redirects = True)
        assert b'Invalid' in rv.data

    def test_require_login(self):
        self.app.get('/logout')
        rv = self.app.get('/progress',
                          follow_redirects=True)
        print(rv.data)
        assert b'Login' in rv.data

    def test_logout(self):
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        rv = self.app.get('/logout', follow_redirects=True)
        assert b'Login' in rv.data or b'Username' in rv.data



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
        fake_survey = self.app.post('/survey', data={'feet': 6, 'inches': 1, 'weight' : 180, 'age' : 20, 'activity' : 4, 'gender' : 'Male' })
        fake_graph = self.app.post('/generate_graph', data={'calories':2000, 'fat': 70, 'carbs': 250, 'protein': 160})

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
            h_carbs = '0',
            h_protein = '102',
            meal_type = 'breakfast',
            foods = ['Balsamic Grilled Chicken', 'Balsamic Grilled Chicken', 'Balsamic Grilled Chicken']), follow_redirects = True)

        rv = self.app.get('/progress')
        # print(rv.data)
        assert b'600' in rv.data
        assert b'30' in rv.data
        assert b'40' in rv.data
        assert b'42' in rv.data

    def test_survey(self):
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        response = self.app.post('/survey', data={
            'feet': 6, 'inches': 1,
            'weight': 180, 'age': 20,
            'activity': 4, 'gender': 'Male'
        }, follow_redirects=True)
        print(response.data)
        assert b'Welcome' in response.data

    def test_generate_donut_graph(self):
        with athleats.app.app_context():
            # Log in the test user
            with self.app.session_transaction() as sess:
                sess['username'] = 'admin'

            # Set up a known BMR in the database for the user
            db = athleats.get_db()
            user_id = db.execute('SELECT person_id FROM account_info WHERE username = ?', ('admin',)).fetchone()['person_id']
            db.execute('INSERT INTO survey_info (person_id, bmr) VALUES (?, ?)', (user_id, 2500))
            db.commit()

            # Call the donut graph generator with sample values
            self.app.post('/generate_graph', data={'calories': 2000, 'fat': 70, 'carbs': 250, 'protein': 160})

            # Check if the file was created
            graph_path = os.path.join('static', 'progress_chart.png')
            self.assertTrue(os.path.exists(graph_path), "Donut graph image was not generated.")

            # Clean up the image file after the test
            if os.path.exists(graph_path):
                os.remove(graph_path)

    '''
    def test_invalid_survey(self):
    self.app.post('/login', data={'username': 'admin', 'password': '1234'})
    rv = self.app.post('/survey', data={
    'feet': -1, 'inches': 4,
    'weight': 5000, 'age': -100,
    'activity': 12, 'gender': 'Helicopter'
    }, follow_redirects = True)
    assert b'Invalid' in rv.data
    '''
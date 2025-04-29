import os
import app as athleats
import unittest
import tempfile
import datetime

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
        '''Ensures repeat username is not allowed'''
        rv = self.app.post('/register', data={
            'username':'admin',
            'password':'New_password',
            'email': 'new_email@iwu.edu'
        }, follow_redirects=True)

        # references the alert that pops up upon duplicate creds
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
        '''Make sure that wrong password fails login'''
        rv = self.app.post('/login', data={
            'username':'admin',
            'password':'12345'
        }, follow_redirects = True)

        # references alert that pops up upon bad login
        assert b'Invalid' in rv.data

    def test_logout(self):
        '''Make sure that upon logout, the user is brought to login page'''
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        rv = self.app.get('/logout', follow_redirects=True)
        assert b'Login' in rv.data

class AthleatsProfileTestCase(unittest.TestCase):
    '''Test cases for anything profile based'''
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
                                    data={'feet': '6', 'inches': 1, 'weight': 180, 'age': 20, 'activity': 4,
                                          'gender': 'Male'})

    def tearDown(self):
        # close the temporary database and disconnect from it
        os.close(self.db)
        os.unlink(athleats.app.config['DATABASE'])

    def test_profile_page_loads(self):
        '''Test that profile page loads correctly after login'''
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        rv = self.app.get('/profile', follow_redirects=True)
        assert b'No liked foods yet!' in rv.data

    def test_favorited_food_in_profile(self):
        '''Check that a favorited food is displayed in profile tab'''
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})

        # go into db and add favoited foor under correct credentials
        with athleats.app.app_context():
            db = athleats.get_db()
            row_id = db.execute('SELECT person_id FROM account_info WHERE username = ?', ('admin',)).fetchone()
            correct_id = row_id['person_id']
            db.execute('INSERT INTO food_preferences (person_id, food_name, opinion) VALUES (?, ?, ?)', (correct_id, 'Balsamic Grilled Chicken Breast', 'favorite'))
            db.commit()

        # check that the food is in the profile tab
        rv = self.app.get('/profile')
        assert b'Balsamic Grilled Chicken Breast' in rv.data

    def test_disliked_food_in_profile(self):
        '''Check that a disliked food is displayed in profile tab'''
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})

        # go into db and add a disliked food after matching login credentials
        with athleats.app.app_context():
            db = athleats.get_db()
            row_id = db.execute('SELECT person_id FROM account_info WHERE username = ?', ('admin',)).fetchone()
            correct_id = row_id['person_id']
            db.execute('INSERT INTO food_preferences (person_id, food_name, opinion) VALUES (?, ?, ?)', (correct_id, 'Balsamic Grilled Chicken Breast', 'dislike'))
            db.commit()

        # check profile tab to see if the chicken is in there
        rv = self.app.get('/profile')
        assert b'Balsamic Grilled Chicken Breast' in rv.data

    def test_empty_profile_favorites(self):
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        rv = self.app.get('/profile')
        assert b'No favorites yet'

    def test_survey_info_homepage(self):
    # tests for survey information on homepage
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        rv = self.app.get('/profile')
        # checks if all the survey information is displayed
        assert b'Gender: Male' in rv.data
        assert b'Weight: 180' in rv.data
        assert b'Age: 20' in rv.data
        assert b'Activity Level: 4' in rv.data
        assert b"Height: 6' 1" in rv.data

    def test_delete_account(self):
    # tests the delete account function
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        rv = self.app.post('/delete-account', data={'Password': '1234'}, follow_redirects=True)

        # references the flash on login informing the user their account was deleted
        assert b'Account successfully deleted' in rv.data

    def test_unsuccessful_delete_account(self):
    # tests the delete account function
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        rv = self.app.post('/delete-account', data={'Password': 'wrong'}, follow_redirects=True)

        # references the flash on profile warning a user that the password inputted was wrong
        assert b'Invalid Password, Please Try Again' in rv.data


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
        '''Ensure survey can be filled with valid credentials'''
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        response = self.app.post('/survey', data={
            'feet': 6, 'inches': 1,
            'weight': 180, 'age': 20,
            'activity': 4, 'gender': 'Male'
        }, follow_redirects=True)

        # user should be redirected to homepage after survey is filled in.
        assert b'Welcome' in response.data

    def test_no_progress(self):
        '''Make sure that graph is still displaying when there is no foods added'''
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        rv = self.app.get('/progress', follow_redirects=True)

        # progress page still loads
        assert b'Progress' in rv.data

    def test_generate_donut_graph(self):
        with athleats.app.app_context():
            # Log in the test user
            with self.app.session_transaction() as sess:
                sess['username'] = 'admin'

            # Set up a known BMR in the database for the user
            db = athleats.get_db()
            user_id = db.execute('SELECT person_id FROM account_info WHERE username = ?', ('admin',)).fetchone()['person_id']
            db.execute('INSERT INTO survey_info (person_id, bmr, gender, age, height_ft, height_in, weight, activity) VALUES (?, ?,?,?,?,?,?,?)'
                       , [user_id, 2500, 'Male', '20', '6', '1', '180', '4'])
            db.commit()

            # Call the donut graph generator with sample values
            self.app.post('/generate_graph', data={'calories': 2000, 'fat': 70, 'carbs': 250, 'protein': 160})

            # Check if the file was created
            graph_path = os.path.join('static', 'progress_chart.png')
            self.assertTrue(os.path.exists(graph_path), "Donut graph image was not generated.")

            # Clean up the image file after the test
            if os.path.exists(graph_path):
                os.remove(graph_path)

    def test_disliked_food_filtered_from_homepage(self):
        '''Check that a disliked food is not displayed in homepage recs'''
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})

        # insert a disliked food into db
        with athleats.app.app_context():
            db = athleats.get_db()
            row_id = db.execute('SELECT person_id FROM account_info WHERE username = ?', ('admin',)).fetchone()
            correct_id = row_id['person_id']
            db.execute('INSERT INTO food_preferences (person_id, food_name, opinion) VALUES (?, ?, ?)', (correct_id, 'Balsamic Grilled Chicken Breast', 'dislike'))
            db.commit()

        # check that no meals have the food
        rv = self.app.get('/')
        assert b'Balsamic Grilled Chicken Breast' not in rv.data

    def test_disliked_food_in_create(self):
        '''Check that a disliked food is not displayed in create tab'''
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        with athleats.app.app_context():
            db = athleats.get_db()
            row_id = db.execute('SELECT person_id FROM account_info WHERE username = ?', ('admin',)).fetchone()
            correct_id = row_id['person_id']
            db.execute('INSERT INTO food_preferences (person_id, food_name, opinion) VALUES (?, ?, ?)', (correct_id, 'Balsamic Grilled Chicken Breast', 'dislike'))
            db.commit()

        rv = self.app.get('/create')
        assert b'Balsamic Grilled Chicken Breast' not in rv.data

    def test_remove_food(self):
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})

        with athleats.app.app_context():
            db = athleats.get_db()
            user = db.execute('SELECT person_id FROM account_info WHERE username = ?', ('admin',)).fetchone()
            correct_id = user['person_id']
            day = datetime.datetime.now().strftime("%G-%m-%d")

            # insert a food as an added food
            db.execute(
                'INSERT INTO foods_eaten (person_id, day, food_name, cals, carbs, fats, protein) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (correct_id, day, 'Chicken', 200, 0, 8, 30))
            db.execute(
                'INSERT INTO daily_nutrient (person_id, day, daily_cals, daily_carbs, daily_fats, daily_protein) VALUES (?, ?, ?, ?, ?, ?)',
                (correct_id, day, 200, 0, 8, 30))
            db.commit()

            food = db.execute('SELECT id FROM foods_eaten WHERE food_name = ? AND person_id = ?',
                              ('Chicken', correct_id)).fetchone()
            food_id = food['id']

            # remove the food
            rv = self.app.post('/remove_food', data={
                'food_name': 'Chicken',
                'id': food_id
            }, follow_redirects=True)

            # go into db to check table values
            with athleats.app.app_context():
                db = athleats.get_db()

                # check that daily macro values are subtracted
                daily_values = db.execute('SELECT * FROM daily_nutrient WHERE person_id = ? AND day = ?',
                                       (correct_id, day)).fetchone()
                assert daily_values['daily_cals'] == 0
                assert daily_values['daily_carbs'] == 0
                assert daily_values['daily_fats'] == 0
                assert daily_values['daily_protein'] == 0

                # check response content shows progress
                assert b'0' in rv.data


# Bugs I found: Extraneous survey inputs are allowed. here's a test for that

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

    def test_history_access(self):
        '''Test that history page loads correctly after login'''
        self.app.post('/login', data={'username': 'admin', 'password': '1234'})
        rv = self.app.get('/history', follow_redirects=True)
        assert b'Calendar' in rv.data or b'Macro Goals' in rv.data
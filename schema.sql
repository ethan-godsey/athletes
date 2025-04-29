drop table if exists account_info;
create table account_info (
  person_id integer primary key autoincrement,
  username text not null unique,
  password text not null unique,
  email text not null
);

drop table if exists survey_info;
create table survey_info (
    survey_id integer primary key autoincrement,
    person_id integer,
    bmr integer not null,
    gender text not null,
    age integer not null,
    height_ft integer not null,
    height_in integer not null,
    weight integer not null,
    activity integer not null,
    foreign key (person_id) references account_info(person_id)
);

drop table if exists daily_nutrient;
create table daily_nutrient (
    nutrient_id integer primary key autoincrement,
    day date not null,
    daily_cals float not null,
    daily_fats float not null,
    daily_protein float not null,
    daily_carbs float not null,
    person_id integer,
    foreign key (person_id) references account_info(person_id)
);

drop table if exists foods_eaten;
create table foods_eaten (
    id INTEGER PRIMARY KEY AUTOINCREMENT ,
    person_id INTEGER,
    day date NOT NULL,
    food_name TEXT NOT NULL,
    cals INTEGER NOT NULL,
    protein INTEGER NOT NULL,
    carbs INTEGER NOT NULL,
    fats INTEGER NOT NULL,
    FOREIGN KEY (person_id) references account_info(person_id)
);

drop table if exists food_preferences;
create table food_preferences (
    id INTEGER PRIMARY KEY AUTOINCREMENT ,
    person_id INTEGER,
    food_name TEXT NOT NULL,
    opinion TEXT NOT NULL,
    FOREIGN KEY (person_id) references account_info(person_id)
);
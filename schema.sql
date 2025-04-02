drop table if exists account_info;
create table account_info (
  id integer primary key autoincrement,
  username text not null unique,
  password text not null unique,
  email text not null
);

drop table if exists survey_info;
create table survey_info (
    id integer primary key autoincrement,
    bmr integer not null
);

drop table if exists favorite_foods;
create table favorite_foods (
    id integer primary key autoincrement,
    food text not null unique
);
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
    username text not null,
    bmr integer not null,
    foreign key (username) references account_info(username)
);
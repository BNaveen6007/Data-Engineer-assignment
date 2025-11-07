# MovieLens + OMDb ETL Project (MySQL)

This project is based on the Data Engineering assignment.
I used Python, MovieLens dataset, OMDb API and MySQL to build an ETL pipeline.

# Project Architecture Diagram:

CSV → Python ETL → OMDb API → Cleaned Data → MySQL → SQL Queries

# Task 1 → Environment Setup

# Task 2 → Data Sources

# Task 3 → Data Modeling

# Task 4 → ETL Pipeline

# Task 5 → SQL Queries

# Task 1: Environment Setup (Task 1)

1.1 First i Created a project folder named as TS WORKS and Created a virtual environment.

# Folder Structure Section:

project/
│ etl.py
│ schema.sql
│ queries.sql
│ README.md
│ requirements.txt
│ .env
└── data/
movies.csv
ratings.csv

# How This Folder Structure Works.

# Step 1: ETL reads data from data/

etl.py loads movies.csv and ratings.csv

# Step 2: ETL reads .env

Gets the OMDb API key.

# Step 3: ETL reads schema.sql

Creates MySQL tables if they don’t exist.

# step 4: ETL transforms the data

Cleans titles
Extracts year
Creates decade
Calls OMDb API
Splits genres

# Step 5: ETL loads data into MySQL

Fills movies, ratings, movie_genres tables

# Step 6: You run queries.sql

This answers analytical questions

# Step 7: README.md tells how everything was done

This README is written to clearly explain the full project for assignment submission.

# 1.2 Tools I Used

For this project:
Python (for ETL)
MySQL (database)
VS Code (code editor)
MovieLens dataset (local CSV files)
OMDb API (external API)

# 1.3 Installing Python Libraries

pip install -r requirements.txt

requirements.txt contains:
pandas
SQLAlchemy
requests
python-dotenv
mysql-connector-python

# 1.4 MySQL Database Setup:

CREATE DATABASE moviesdb;

# 1.5 Environment Variables

OMDB_API_KEY=thewdb

# 1.6 Added .env file

This is the heart of the project.
It performs the entire Extract → Transform → Load process.

# 1.7 How to Run This Project in VS Code

# Step 1: Open the project in VS Code

Open VS Code
Go to File → Open Folder
Select your project folder (TS WORKS)

# Step 2: Open a terminal

Go to:Terminal → New Terminal

# Step 3: Activate virtual environment

venv\Scripts\activate

# Step 4: Run the ETL script

python etl.py

# Task 2: Data Sources

# 2.1 Local CSV Files (MovieLens)

Downloaded from:
https://grouplens.org/datasets/movielens/latest/
Files used:
movies.csv
ratings.csv
I placed both files inside the data/ folder.

# 2.2 External API (OMDb API)

OMDb gives:
Director
Plot
IMDb Rating
Box Office

I used the API link:
http://www.omdbapi.com/
I fetched data for the first 200 movies to avoid slow API calls.

# Task 3: Data Modeling (schema.sql File)

I designed 3 tables for the database.

# 3.1 movies table

Stores movie information + extra data from OMDb.
Created table for movies.

CREATE TABLE IF NOT EXISTS movies (
movie_id INT PRIMARY KEY,
title VARCHAR(255) NOT NULL,
year INT,
genres VARCHAR(255),
decade VARCHAR(20),
director VARCHAR(255),
plot TEXT,
box_office VARCHAR(100),
imdb_rating FLOAT,
INDEX idx_movies_year (year),
INDEX idx_movies_decade (decade)
);

# 3.2 ratings table

Stores user ratings for each movie.
Created table for ratings.

CREATE TABLE IF NOT EXISTS ratings (
user_id INT NOT NULL,
movie_id INT NOT NULL,
rating FLOAT NOT NULL,
timestamp DATETIME NOT NULL,
PRIMARY KEY (user_id, movie_id, timestamp),
INDEX idx_ratings_movie (movie_id),
INDEX idx_ratings_user (user_id)
);

# 3.3 movie_genres table

Stores one row per genre.
Created table for movie_genres.

CREATE TABLE IF NOT EXISTS movie_genres (
movie_id INT NOT NULL,
genre VARCHAR(100) NOT NULL,
PRIMARY KEY (movie_id, genre),
INDEX idx_genre (genre),
INDEX idx_movie (movie_id)
);

# 3.4 Understanding the Relationships Between the Data

In this project, the data has clear relationships:

# 1. Movies → Ratings (One-to-Many)

One movie can have many ratings.
Ratings table links using movie_id.

# 2. Movies → Genres (Many-to-Many)

One movie can have many genres and one genre can belong to many movies.
So I used a separate table movie_genres (movie_id, genre).

# 3. Users → Ratings (One-to-Many)

One user can give ratings for many movies.

# Why this design is good ?

Avoids repeating data
Makes queries simple and fast
Supports all assignment questions

# Task 4: ETL Pipeline (etl.py) (ETL = Extract → Transform → Load)

The ETL pipeline follows:
Extract → Transform → Load → SQL Analysis
This ETL pipeline is the main part of the assignment.

# A.Extract (the script collects raw data.)

Extract data from CSV files:
Read movies.csv
Read ratings.csv
Converts them into pandas DataFrames.
If CSVs are missing, it throws an error.

# 1.Fetching Data From OMDb API

For each movie the script requests more details from OMDb:
Director
Plot
Box Office
IMDb Rating

# 2.Handling API Title Mismatches

MovieLens titles look like:Toy Story (1995)
I cleaned them to:Toy Story.

# 3.Caching API Responses

To reduce API calls and avoid rate limits:
Used omdb_cache.json.
Speeds up repeated ETL runs.

# B.Transform

This is the biggest part.

# 1.Cleaning Titles

MovieLens titles look like:Toy Story (1995)
I cleaned them to:Toy Story.

# 2.Extracting Year

Using regex, I got the year 1995 from title.

# 3.Creating Decade

1995 → 1990s

# 4.Converting Rating Timestamps

MovieLens timestamps are numbers like 1234567890.
I converted them into readable date-time 1998-01-24 15:15:49.

# 5.OMDb API Enrichment

For the first 200 movies, I fetched:

Director
Plot
Box office
IMDb rating
All these are merged with MovieLens data to create an enriched movie table.

# To prevent errors:

API errors are skipped.
Invalid data types are cleaned.

# 6.Splitting Genres

MovieLens genres look like:Adventure|Fantasy|Animation
After splitting them:
movie_id | genre
1 | Adventure
1 | Fantasy
1 | Animation

# C.Load

After transformation, I loaded:
movies → movies table
ratings → ratings table
movie_genres → movie_genres table

using SQLAlchemy.
I used if_exists="replace" so no duplicates are created.

# Task 5: SQL Analytical Questions (queries.sql)

After loading data into MySQL, I wrote queries to answer the assignment questions.

# 1. Movie with the highest average rating

SELECT m.title, AVG(r.rating) AS avg_rating FROM movies m
JOIN ratings r ON m.movie_id = r.movie_id
GROUP BY m.movie_id, m.title
ORDER BY avg_rating DESC
LIMIT 1;

# 2. Top 5 genres with highest average rating

SELECT mg.genre, AVG(r.rating) AS avg_rating FROM movie_genres mg
JOIN ratings r ON mg.movie_id = r.movie_id
GROUP BY mg.genre
ORDER BY avg_rating DESC
LIMIT 5;

# 3. Director with the most movies

SELECT director, COUNT(\*) AS movie_count FROM movies
WHERE director IS NOT NULL AND director <> ''
GROUP BY director
ORDER BY movie_count DESC
LIMIT 1;

# 4. Average rating of movies released each year

SELECT m.year, AVG(r.rating) AS avg_rating FROM movies m
JOIN ratings r ON m.movie_id = r.movie_id
WHERE m.year IS NOT NULL
GROUP BY m.year
ORDER BY m.year;

# Design Choices & Assumptions

# 1. I used 3 tables

movies → stores main movie info + OMDb data
ratings → stores all user ratings
movie_genres → stores one row per genre

Assumption: this design makes it easier to run SQL queries like top genres or ratings per year.

# 2.cleaned the movie titles

MovieLens titles have years in brackets.
OMDb sometimes fails because of that.
So I removed the year in the title before calling OMDb.

Assumption: clean title = better API matching

# 3.Enriched only the first 200 movies

OMDb API is slow and rate-limited.
To keep the ETL fast and stable, I used only 200 movies.

Assumption: this is enough to show external API usage.

# 4.created the decade column

Decade helps in grouping movies (1990s, 2000s).
Assumption: this is useful for bonus analysis.

# 5.I used if_exists="replace"

This avoids duplicate rows when running the ETL many times.
Assumption: full refresh is OK for this assignment.

# Challenges Faced & How I Solved Them

1. Some movies had no year
   This broke the decade calculation.
   I added safe functions to skip missing years.

2. Titles did not match OMDb
   OMDb did not accept titles with year included.
   I cleaned titles before calling the API.

3. OMDb API was slow
   I limited to 200 movies + added caching + small delay.

4. Some OMDb fields were missing (N/A)
   I stored them as NULL instead of crashing the script.

5. Genres were stored as a single string
   Action|Comedy|Drama is not good for SQL.
   I split them and created a proper movie_genres table.

6. Timestamps were unreadable
   Numbers like “881250949” didn’t make sense.
   I converted them to real date-time format.

7. ETL created duplicates on re-run
   Using replace mode fixed the issue.

# Conclusion & What I Learned

This project helped me understand how an ETL pipeline works in real life.
I learned how to read data from CSV files, clean it, add extra details from the OMDb API, and save everything into MySQL.
I also learned how to design tables and write SQL queries to get useful results.
Overall, this project covers all the tasks in the assignment and helped me understand the full data engineering process step by step

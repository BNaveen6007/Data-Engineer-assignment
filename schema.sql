# MOVIES TABLE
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

# RATINGS TABLE
CREATE TABLE IF NOT EXISTS ratings (
    user_id INT NOT NULL,
    movie_id INT NOT NULL,
    rating FLOAT NOT NULL,
    timestamp DATETIME NOT NULL,
    PRIMARY KEY (user_id, movie_id, timestamp),
    INDEX idx_ratings_movie (movie_id),
    INDEX idx_ratings_user (user_id)
);

# MOVIE GENRES TABLE
CREATE TABLE IF NOT EXISTS movie_genres (
    movie_id INT NOT NULL,
    genre VARCHAR(100) NOT NULL,
    PRIMARY KEY (movie_id, genre),
    INDEX idx_genre (genre),
    INDEX idx_movie (movie_id)
);

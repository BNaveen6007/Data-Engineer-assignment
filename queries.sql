# 1. Which movie has the highest average rating?
SELECT m.title,AVG(r.rating) AS avg_rating FROM movies m
JOIN ratings r ON m.movie_id = r.movie_id
GROUP BY m.movie_id, m.title
ORDER BY avg_rating DESC
LIMIT 1;

# 2. What are the top 5 movie genres that have the highest average rating?
SELECT mg.genre,AVG(r.rating) AS avg_rating FROM movie_genres mg
JOIN ratings r ON mg.movie_id = r.movie_id
GROUP BY mg.genre
ORDER BY avg_rating DESC
LIMIT 5;

# 3. Who is the director with the most movies in this dataset?
SELECT director,COUNT(*) AS movie_count FROM movies
WHERE director IS NOT NULL AND director <> ''
GROUP BY director
ORDER BY movie_count DESC
LIMIT 1;

# 4. What is the average rating of movies released each year?
SELECT m.year,AVG(r.rating) AS avg_rating FROM movies m
JOIN ratings r ON m.movie_id = r.movie_id
WHERE m.year IS NOT NULL
GROUP BY m.year
ORDER BY m.year;

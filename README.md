# 🎬 AI Movie Recommendation System

A Hybrid Movie Recommendation System built using Machine Learning, Streamlit, and the TMDB API. The application recommends similar movies based on genres, user tags, and ratings while displaying posters, ratings, release dates, and movie overviews.

---

## 🚀 Features

- Hybrid Movie Recommendation System
- Content-Based Filtering
- TF-IDF Vectorization
- Cosine Similarity
- Weighted Rating Recommendation
- TMDB API Integration
- Movie Posters
- Movie Ratings
- Release Dates
- Movie Overview
- Interactive Streamlit UI

---

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Scikit-learn
- Requests
- TMDB API
- Pickle

---

## 📂 Project Structure

```
AI-Movie-Recommendation-System
│
├── app
│   ├── app.py
│   └── recommender.py
│
├── src
│   ├── build_model.py
│   ├── build_hybrid_model.py
│   ├── build_weighted_model.py
│   └── build_final_model.py
│
├── data
│   ├── movies.csv
│   ├── ratings.csv
│   ├── tags.csv
│   └── links.csv
│
├── models
│   ├── movies.pkl
│   └── similarity.pkl
│
├── .env
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

Clone the repository

```bash
git clone <your-github-repository-url>
```

Move into the project

```bash
cd AI-Movie-Recommendation-System
```

Create virtual environment

```bash
python -m venv venv
```

Activate virtual environment

Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
streamlit run app/app.py
```

---

## 🔑 TMDB API

Create a free API key from:

https://developer.themoviedb.org/

Create a `.env` file

```env
TMDB_API_KEY=YOUR_API_KEY
```

---

## 📸 Application

- Search Movie
- Get Top Recommendations
- View Posters
- View Ratings
- View Release Date
- Read Movie Overview

---

## 📈 Machine Learning Workflow

1. Load Dataset
2. Data Cleaning
3. Merge Movies, Ratings, Tags & Links
4. TF-IDF Vectorization
5. Cosine Similarity
6. Hybrid Recommendation
7. TMDB API Integration
8. Streamlit Deployment

---

## 👨‍💻 Author

Developed by **Varshith Kollepara**
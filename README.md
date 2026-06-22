# 🏠 World Real Estate Explorer

A Django web application to explore global real estate listings using MongoDB, PyMongo, and Matplotlib.

---

## 📁 Project Structure

```
real_estate_project/
├── data/
│   └── world_real_estate_data.csv      # Dataset
├── realestate/                          # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── realestate_app/                      # Main Django app
│   ├── templates/realestate_app/
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── search.html
│   │   └── result.html
│   ├── templatetags/
│   │   └── dict_filters.py
│   ├── db.py                            # MongoDB connection
│   ├── views.py                         # Page logic
│   └── urls.py
├── static/
│   ├── css/style.css
│   └── images/                          # Generated graphs saved here
├── load_data.py                         # One-time data loader
├── manage.py
└── requirements.txt
```

---

## ⚙️ Setup Instructions

### 1. Prerequisites
- Python 3.10+
- MongoDB running locally on port 27017

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Load data into MongoDB (run once)
```bash
python load_data.py
```

### 4. Start the Django server
```bash
python manage.py runserver
```

### 5. Open in browser
```
http://127.0.0.1:8000/
```

---

## 📄 Pages

| Page    | URL        | Description                              |
|---------|------------|------------------------------------------|
| Home    | `/`        | Dataset summary, stats, sample records   |
| Search  | `/search/` | Filter by location and minimum price     |
| Result  | `/result/` | Filtered table + price distribution chart|

---

## 🛠️ Tech Stack

- **Backend**: Django 4.x
- **Database**: MongoDB via PyMongo
- **Data Processing**: Pandas
- **Charts**: Matplotlib
- **Frontend**: HTML5 + CSS3 (no frameworks)

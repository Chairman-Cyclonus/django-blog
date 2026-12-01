# Django Girls Blog

This project follows the [Django Girls tutorial](https://tutorial.djangogirls.org/en/) through form validation, immediately before Edit form. It uses Bootstrap and custom CSS, a shared base template, individual post pages, and a form for creating and publishing posts.

## Run in VS Code on Windows

Open the inner `django-blog` folder, where `manage.py` is located. In the integrated PowerShell terminal, run these commands with Python 3.10 or newer installed.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_posts
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe manage.py runserver
```

Open [the blog](http://127.0.0.1:8000/) and click a title to view its post. To create a post, run `manage.py createsuperuser` with the same Python executable, sign in to [Django admin](http://127.0.0.1:8000/admin/), then return to the blog and click **+ New post**. An empty submission shows validation errors. A valid submission publishes the post and opens its detail page.


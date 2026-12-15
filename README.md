# Django Girls Blog

Open the folder containing manage.py in VS Code. In a Windows PowerShell terminal, run these commands with Python 3.12–3.14 installed.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py test
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe manage.py runserver
```

THIS WAS HELLLLLLL

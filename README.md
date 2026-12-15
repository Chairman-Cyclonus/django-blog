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

Open http://127.0.0.1:8000/ and log in with the account you created. Keep debug mode local. The project generates a temporary secret key when DJANGO_SECRET_KEY is unset, so restarting the server may sign you out.

## Walkthrough

1. Select **New post**. Try saving with a blank title, then fill in both fields and save the draft.
2. Find it under **Drafts**. Edit it, save changes and select **Publish**.
3. Open the blog in a private browser window. Choose **Add comment** on the published post and submit a name and comment.
4. Refresh the signed-in post page. Approve the pending comment and refresh the private window to see the comment and the updated count on the home page.
5. Try **Remove** on a comment or **Delete post** on a practice post. Deleting a post also deletes its comments.

Authors manage their own posts and comments on those posts. Staff can manage all posts. Visitors can read published posts and submit comments for approval. The ZIP excludes the database and accounts. To add two sample posts, run `.\.venv\Scripts\python.exe manage.py seed_posts`.

## Tutorial references

Adapted from the Django Girls tutorials under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include author permissions, POST forms for actions and Django 5.2 compatibility.

- [Django Forms](https://tutorial.djangogirls.org/en/django_forms/)
- [Secure your website](https://tutorial-extensions.djangogirls.org/en/authentication_authorization/)
- [Add more to your website](https://tutorial-extensions.djangogirls.org/en/homework/)
- [Create comment model](https://tutorial-extensions.djangogirls.org/en/homework_create_more_models/)

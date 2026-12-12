You are working on an **existing Django project**. Your task is to **ONLY create and display the code required for the requested implementation**.

# CRITICAL OUTPUT RULES

* **Only display code.**
* Do not explain the code.
* Do not provide introductions or conclusions.
* Do not describe steps unless they are code comments required for understanding.
* Do not generate Markdown explanations outside code blocks.
* For every file, clearly display its path as a comment inside the code block.
* Generate complete working code, not pseudocode.
* Do not use placeholders such as `...`, `TODO`, or "implement later".
* Do not recreate existing authentication functionality.
* Do not modify the existing `CustomUser` model unless absolutely required for compatibility.
* Maintain compatibility with the existing project structure.

---

# EXISTING AUTHENTICATION APP

The project already contains a Django app named:

```text
myapp
```

User authentication is already implemented.

The project already uses:

```python
AUTH_USER_MODEL = 'myapp.CustomUser'
```

Therefore:

* Do not create another User model.
* Do not create another authentication app.
* Do not change `AUTH_USER_MODEL`.
* Use:

```python
from django.conf import settings
```

and:

```python
settings.AUTH_USER_MODEL
```

for relationships with users.

Use the existing `myapp.CustomUser` for all user relationships.

The existing authentication features include or will handle:

* Login
* Logout
* Registration
* Profile
* Edit Profile
* Change Password
* Password Reset

Your implementation must integrate with this existing user system.

---

# APPS TO CREATE

Create the following Django apps and all required code:

```text
modelapp/
patient/
caretaker/
doctor/
```

The main new application is:

```text
modelapp
```

It must contain the complete assessment and AI prediction workflow.

---

# PROJECT PURPOSE

Build a **Parkinson's and Alzheimer's Screening and Patient Management System**.

The system must support:

* Parkinson/Alzheimer screening assessment which takes spiral or wave drawing as input next 
* Dynamic questionnaires like pee color etc
* Questionnaire response storage in sqlite
* Prediction result storage
* Patient management
* Doctor/admin management
* Caretaker management
* Dashboard analytics
* Recommendations
* Lifestyle guidance
* Doctor notes

The result must always be presented as a **screening result**, not a guaranteed medical diagnosis.

Display a disclaimer on all result pages:

```text
This AI-generated result is intended for screening and educational support only.
It is not a definitive medical diagnosis and does not replace professional
medical evaluation, diagnosis, or treatment.
```

---

# IMPORTANT CHANGE: IMAGE UPLOAD

For this version, support the following image formats:

```text
PNG
JPG
JPEG
```
The image upload form must use:

```html
accept=".png,.jpg,.jpeg,image/png,image/jpeg"
```

Validate uploads on the server side.

Use:

```python
Pillow
```

Validation requirements:

* Only PNG, JPG, and JPEG.
* Validate file extension.
* Validate MIME/content type where available.
* Use Pillow to verify that the uploaded file is a valid image.
* Reject corrupted images.
* Add a configurable maximum file size.
* Prevent invalid files from reaching the prediction pipeline.

Display:

```text
Only PNG, JPG, and JPEG image files are supported.
```

For invalid files:

```text
Invalid image file. Please upload a valid PNG, JPG, or JPEG image.
```

# 2. ASSESSMENT MODEL

Create an `Assessment` model.

It must be connected to the existing user:

```python
patient = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name="assessments"
)
```


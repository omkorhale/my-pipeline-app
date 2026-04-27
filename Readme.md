Here is the complete deployment pipeline from scratch — every file, every command, every concept explained.---

## What You Will Need (Install First)

Before writing a single line of code, install these two tools:

**Docker Desktop** — download from https://www.docker.com/products/docker-desktop and install it. It runs containers on your machine.

**Git** — download from https://git-scm.com and install with default options.

Verify both work by opening a terminal and running:
```bash
docker --version
git --version
```

---

## Part 1 — Create the Application

### Step 1 — Create the project folder

```bash
my-pipeline-app
cd my-pipeline-app


```

Your folder should look like this when done:
```
my-pipeline-app/
├── app.py
├── requirements.txt
├── Dockerfile
├── Jenkinsfile
├── templates/
│   └── index.html
└── tests/
    └── test_app.py
```

---

### Step 2 — Create `app.py`

This is the main Python web application using Flask.

```python
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'pipeline-secret-key'

# In-memory list to store registrations (no database needed)
registrations = []

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name  = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        event = request.form.get('event', '').strip()

        # Validate: all fields must be filled
        if not name or not email or not event:
            flash('All fields are required.', 'error')
        else:
            registrations.append({
                'name':  name,
                'email': email,
                'event': event
            })
            flash(f'Successfully registered {name} for {event}!', 'success')
            return redirect(url_for('index'))

    return render_template('index.html', registrations=registrations)


@app.route('/health')
def health():
    """Health check endpoint used by the CI pipeline to verify the app is alive."""
    return {'status': 'ok'}, 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7002, debug=True)
```

---

### Step 3 — Create `templates/index.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Event Registration</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: Arial, sans-serif;
      background: #f4f6f8;
      display: flex;
      justify-content: center;
      padding: 40px 20px;
    }
    .container { width: 100%; max-width: 680px; }
    h1 { color: #2c3e50; margin-bottom: 24px; font-size: 28px; }
    h2 { color: #2c3e50; margin: 28px 0 16px; font-size: 20px; }

    .alert {
      padding: 12px 16px;
      border-radius: 6px;
      margin-bottom: 20px;
      font-size: 14px;
    }
    .alert-success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
    .alert-error   { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }

    form {
      background: white;
      padding: 28px;
      border-radius: 8px;
      border: 1px solid #dde1e7;
    }
    label {
      display: block;
      font-weight: bold;
      font-size: 14px;
      color: #555;
      margin-bottom: 6px;
      margin-top: 16px;
    }
    label:first-of-type { margin-top: 0; }
    input[type="text"],
    input[type="email"],
    select {
      width: 100%;
      padding: 10px 12px;
      border: 1px solid #ccc;
      border-radius: 6px;
      font-size: 14px;
      background: #fafafa;
    }
    input:focus, select:focus {
      outline: none;
      border-color: #4CAF50;
      background: white;
    }
    button {
      margin-top: 20px;
      width: 100%;
      padding: 12px;
      background: #4CAF50;
      color: white;
      border: none;
      border-radius: 6px;
      font-size: 15px;
      cursor: pointer;
      font-weight: bold;
    }
    button:hover { background: #43a047; }

    table {
      width: 100%;
      border-collapse: collapse;
      background: white;
      border-radius: 8px;
      overflow: hidden;
      border: 1px solid #dde1e7;
    }
    th {
      background: #4CAF50;
      color: white;
      padding: 12px 16px;
      text-align: left;
      font-size: 14px;
    }
    td {
      padding: 11px 16px;
      font-size: 14px;
      border-top: 1px solid #eee;
      color: #333;
    }
    tr:hover td { background: #f9f9f9; }
  </style>
</head>
<body>
<div class="container">

  <h1>Event Registration Portal</h1>

  {% with messages = get_flashed_messages(with_categories=true) %}
    {% for category, message in messages %}
      <div class="alert alert-{{ category }}">{{ message }}</div>
    {% endfor %}
  {% endwith %}

  <form method="POST" action="/">
    <label for="name">Full Name</label>
    <input type="text" id="name" name="name" placeholder="Enter your full name" required>

    <label for="email">Email Address</label>
    <input type="email" id="email" name="email" placeholder="you@example.com" required>

    <label for="event">Select Event</label>
    <select id="event" name="event" required>
      <option value="">-- Choose an event --</option>
      <option value="Tech Conference 2025">Tech Conference 2025</option>
      <option value="AI and ML Workshop">AI and ML Workshop</option>
      <option value="DevOps Bootcamp">DevOps Bootcamp</option>
      <option value="Cloud Fundamentals">Cloud Fundamentals</option>
    </select>

    <button type="submit">Register Now</button>
  </form>

  {% if registrations %}
  <h2>Registered Participants ({{ registrations|length }})</h2>
  <table>
    <thead>
      <tr>
        <th>#</th>
        <th>Name</th>
        <th>Email</th>
        <th>Event</th>
      </tr>
    </thead>
    <tbody>
      {% for r in registrations %}
      <tr>
        <td>{{ loop.index }}</td>
        <td>{{ r.name }}</td>
        <td>{{ r.email }}</td>
        <td>{{ r.event }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
  {% endif %}

</div>
</body>
</html>
```

---

### Step 4 — Create `requirements.txt`

This tells Python which libraries to install.

```
flask==2.3.2

```

---

### Step 5 — Create `Dockerfile`

The Dockerfile tells Docker how to package the app into a container image.

```dockerfile
# Start from an official lightweight Python image
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Copy requirements first (Docker caches this layer — speeds up rebuilds)
COPY requirements.txt .

# Install all Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY . .

# Expose port 7002 so the container can receive web traffic
EXPOSE 7002

# Command that runs when the container starts
CMD ["python", "app.py"]
```

---

## Part 2 — Test Docker Manually First

Before setting up Jenkins, verify Docker works on its own:

```bash
# Step 1: Build the image (run this from inside my-pipeline-app/)
docker build -t my-pipeline-app:latest .

# Step 2: Run a container from the image
docker run -d -p 7002:5000 --name my-app my-pipeline-app:latest

# Step 3: Check the app responds
curl http://localhost:7002/health
# Expected output: {"status":"ok"}

# Step 4: Open in browser

Go to: http://localhost:7002

# Step 5: Clean up after testing
docker stop my-app
docker rm my-app
```

---

## Part 3 — Create the Jenkinsfile

This is the most important file. It defines the 4 pipeline stages.

```groovy
pipeline {
    agent any

    environment {
        IMAGE_NAME = "my-pipeline-app"
        CONTAINER_NAME = "my-app"
        PORT = "7002"
    }

    stages {

        stage('Clone') {
            steps {
                checkout scm
            }
        }

        stage('Build Image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME} .'
            }
        }

        stage('Remove Old Container') {
            steps {
                sh '''
                    docker stop ${CONTAINER_NAME} || true
                    docker rm ${CONTAINER_NAME} || true
                '''
            }
        }

        stage('Run Container') {
            steps {
                sh '''
                    docker run -d \
                    --name ${CONTAINER_NAME} \
                    -p ${PORT}:${PORT} \
                    ${IMAGE_NAME}
                '''
            }
        }
    }

    post {
        success {
            echo " App deployed at http://localhost:${PORT}"
        }
        failure {
            echo " Pipeline failed. Check logs above."
        }
    }
}
```

---

## Part 4 — Push Code to GitHub

```bash
cd my-pipeline-app

# Initialize git
git init
git add .
git commit -m "Initial commit: Flask app + Dockerfile + Jenkinsfile"

# Connect to your GitHub repo (create an empty repo on github.com first)
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/my-pipeline-app.git
git push -u origin main
```

---

## Part 5 — Run Jenkins in Docker

```bash
# Create a volume so Jenkins data persists across restarts
docker volume create jenkins_home

# Start Jenkins on port 9907 (access via browser on port 8080)
docker run -d --name jenkins -p 9907:8080 -p 50000:50000 -v jenkins_home:/var/jenkins_home -v //var/run/docker.sock:/var/run/docker.sock jenkins/jenkins:lts

# Install Docker CLI inside Jenkins so it can run docker commands


docker exec -it jenkins bash -c "apt-get update && apt-get install -y docker.io"

docker exec -it jenkins docker --version

docker exec -u root jenkins groupadd docker

docker exec -u root jenkins usermod -aG docker jenkins


# Restart Jenkins to apply group membership
docker restart jenkins

# Wait 30 seconds, then get the one-time admin password

docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

Now open your browser: `http://localhost:9907`

1. Paste the password from above
2. Click "Install suggested plugins" — wait about 3 minutes
3. Create your admin username and password
4. Leave the URL as `http://localhost:9907/` → Save and Finish

---

## Part 6 — Create the Jenkins Pipeline Job

1. Click "New Item" on the Jenkins dashboard
2. Enter name: `my-deployment-pipeline`
3. Select "Pipeline" → click OK
4. Scroll to the "Pipeline" section at the bottom
5. Set Definition to: `Pipeline script from SCM`
6. Set SCM to: `Git`
7. Repository URL: `https://github.com/YOUR_USERNAME/my-pipeline-app.git`
8. Branch Specifier: `*/main`
9. Script Path: `Jenkinsfile`
10. Click Save

Then Add Environment Varibles In Jenkins
Go To Setting
In That System
Scroll Down
And Then Tick Environment Variables And Click Add

PATH

/usr/bin:/usr/local/bin:/bin:/usr/sbin:/sbin

11. Click "Build Now"


Watch the stages run in real time by clicking the build number → "Console Output".

---

## Part 7 — Flow of Code from Commit to Deployment (Theory)

This is the conceptual explanation required by the question:

**Step 1 — Developer writes code.** The developer makes changes to the application on their local machine and runs `git add`, `git commit`, and `git push`. The code is now stored on GitHub.

**Step 2 — Jenkins detects the change.** Jenkins either polls the repository periodically (checks for new commits every X minutes) or receives a webhook notification from GitHub the instant code is pushed. Jenkins sees a new commit on the `main` branch and triggers the pipeline defined in the `Jenkinsfile`.

**Step 3 — Checkout.** Jenkins pulls the latest code from GitHub into its own workspace folder. From this point, all stages operate on this fresh copy of the code.

**Step 4 — Build stage.** Jenkins runs `docker build`. Docker reads the `Dockerfile`, pulls the base Python image, installs dependencies from `requirements.txt`, and copies all application files in. The result is a self-contained Docker image tagged with the build number, e.g. `my-pipeline-app:build-7`.

**Step 5 — Test stage.** Jenkins runs `pytest` inside a temporary container created from the image that was just built. The test suite creates a test client that simulates HTTP requests to the Flask app — no real network connections are needed. If any test fails, the pipeline stops here and reports a failure. The temporary container is then deleted.

**Step 6 — Deploy stage.** If all tests pass, Jenkins stops any previously running container (so the old version is taken offline) and starts a new container from the freshly built image. The container runs in the background (`-d`), with port 5000 of the container mapped to port 5000 of the host machine. Jenkins then hits the `/health` endpoint to confirm the app started correctly.

**Step 7 — Build status.** Jenkins prints a summary report showing the job name, build number, image name, container name, app URL, result, and timestamp. The pipeline is marked as SUCCESS in the Jenkins dashboard.

**Step 8 — App is live.** Anyone on the same machine can now open `http://localhost:7002` and use the registration form. The container has `--restart unless-stopped`, meaning it will automatically restart if the machine reboots.

---

## Quick Reference Commands

```bash
# Check pipeline container is running
docker ps

# View app logs
docker logs my-pipeline-app-test

# Open app in browser
# http://localhost:7002

# View Jenkins
# http://localhost:9907

# Stop everything
docker stop jenkins my-pipeline-app-test
docker rm jenkins my-pipeline-app-test

# Rebuild manually without Jenkins
docker build -t my-pipeline-app:manual .
docker run -d -p 7002:5000 --name my-app my-pipeline-app:manual

Command To Run Tests
python -m pytest tests/test_app.py -v
```
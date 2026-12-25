# 1. Use an official, slim Python base image
FROM python:3.10-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy the requirements file into the container
COPY requirements.txt .

# 4. Install the Python dependencies
RUN pip install --no-cache-dir --upgrade pip && pip install -r requirements.txt

# 5. Copy the rest of the application code into the container
COPY . .

# 6. Expose the port the app runs on (for documentation)
EXPOSE 8012

# 7. Define the command to run your app using uvicorn
# The app still runs on port 8000 INSIDE the container
CMD ["uvicorn", "rpg_mail:app", "--host", "0.0.0.0", "--port", "8012"]